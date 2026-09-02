import stripe
from decimal import Decimal

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.db.models import User, Product, Cart, Order, OrderItem, Payment, ReturnRequest
from app.core.config import (
    STRIPE_SECRET_KEY,
    STRIPE_CURRENCY,
    STRIPE_SUCCESS_URL,
    STRIPE_CANCEL_URL,
)

stripe.api_key = STRIPE_SECRET_KEY
from app.auth.router import require_role
from app.auth.roles import UserRole
from app.orders.schemas import OrderResponse, CheckoutResponse, ReturnRequestCreate, ReturnRequestResponse
from datetime import datetime, timedelta, timezone


router = APIRouter(
    prefix="/orders",
    tags=["Orders"],
)


@router.post(
    "",
    response_model=OrderResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_order(
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_role(UserRole.CUSTOMER)
    ),
):
    cart_items = (
        db.query(Cart)
        .filter(Cart.user_id == current_user.id)
        .all()
    )

    if not cart_items:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cart is empty",
        )

    total_amount = Decimal("0.00")
    order_items_data = []

    for cart_item in cart_items:
        product = (
            db.query(Product)
            .filter(Product.id == cart_item.product_id)
            .first()
        )

        if not product:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Product {cart_item.product_id} not found",
            )

        if cart_item.quantity <= 0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid cart quantity",
            )

        if product.stock < cart_item.quantity:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Insufficient stock for {product.name}",
            )

        price = Decimal(str(product.price))
        subtotal = price * cart_item.quantity
        total_amount += subtotal

        order_items_data.append({
            "product": product,
            "quantity": cart_item.quantity,
            "price": price,
            "subtotal": subtotal,
        })

    order = Order(
        user_id=current_user.id,
        total_amount=total_amount,
        order_status="pending",
    )

    db.add(order)
    db.flush()

    for item in order_items_data:
        product = item["product"]

        db.add(
            OrderItem(
                order_id=order.id,
                product_id=product.id,
                product_name=product.name,
                quantity=item["quantity"],
                price=item["price"],
                subtotal=item["subtotal"],
            )
        )

    # Don't reduce stock or clear cart until payment succeeds.
    db.commit()
    db.refresh(order)

    # Trigger Notification
    try:
        from app.notifications.services import create_and_send_notification
        create_and_send_notification(
            db=db,
            user_id=current_user.id,
            notification_type="Order confirmed",
            message=f"Your order #{order.id} has been created and is pending payment."
        )
    except Exception as e:
        print(f"Failed to send notification: {e}")

    return order


@router.post(
    "/checkout",
    response_model=CheckoutResponse,
    status_code=status.HTTP_200_OK,
)
def checkout(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(UserRole.CUSTOMER)),
):
    cart_items = (
        db.query(Cart)
        .filter(Cart.user_id == current_user.id)
        .all()
    )

    if not cart_items:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cart is empty",
        )

    total_amount = Decimal("0.00")
    order_items_data = []
    line_items = []

    for cart_item in cart_items:
        product = db.query(Product).filter(Product.id == cart_item.product_id).first()

        if not product:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Product {cart_item.product_id} not found",
            )

        if cart_item.quantity <= 0 or product.stock < cart_item.quantity:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid quantity or insufficient stock for {product.name}",
            )

        price = Decimal(str(product.price))
        subtotal = price * cart_item.quantity
        total_amount += subtotal

        order_items_data.append({
            "product": product,
            "quantity": cart_item.quantity,
            "price": price,
            "subtotal": subtotal,
        })
        
        line_items.append({
            "price_data": {
                "currency": STRIPE_CURRENCY,
                "unit_amount": int(price * 100),
                "product_data": {
                    "name": product.name,
                },
            },
            "quantity": cart_item.quantity,
        })

    order = Order(
        user_id=current_user.id,
        total_amount=total_amount,
        order_status="pending",
        payment_status="pending",
    )
    db.add(order)
    db.flush()

    for item in order_items_data:
        product = item["product"]
        db.add(
            OrderItem(
                order_id=order.id,
                product_id=product.id,
                product_name=product.name,
                quantity=item["quantity"],
                price=item["price"],
                subtotal=item["subtotal"],
            )
        )
    
    # Initialize Stripe checkout session
    try:
        session = stripe.checkout.Session.create(
            payment_method_types=["card"],
            line_items=line_items,
            mode="payment",
            success_url=STRIPE_SUCCESS_URL,
            cancel_url=STRIPE_CANCEL_URL,
            client_reference_id=str(order.id),
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e),
        )

    # Create Payment record
    payment = Payment(
        order_id=order.id,
        amount=total_amount,
        payment_method="stripe",
        status="pending",
        transaction_id=session.id,
    )
    db.add(payment)
    db.commit()

    # Trigger Notification
    try:
        from app.notifications.services import create_and_send_notification
        create_and_send_notification(
            db=db,
            user_id=current_user.id,
            notification_type="Checkout initiated",
            message=f"Checkout initiated for order #{order.id}. Please complete the payment."
        )
    except Exception as e:
        print(f"Failed to send notification: {e}")

    return {"session_url": session.url, "order_id": order.id}


@router.get(
    "",
    response_model=list[OrderResponse],
)
def get_my_orders(
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_role(UserRole.CUSTOMER)
    ),
):
    return (
        db.query(Order)
        .filter(Order.user_id == current_user.id)
        .order_by(Order.created_at.desc())
        .all()
    )


@router.get(
    "/{order_id}",
    response_model=OrderResponse,
)
def get_order(
    order_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_role(UserRole.CUSTOMER)
    ),
):
    order = (
        db.query(Order)
        .filter(
            Order.id == order_id,
            Order.user_id == current_user.id,
        )
        .first()
    )

    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Order not found",
        )

    return order

@router.post(
    "/{order_id}/return",
    response_model=ReturnRequestResponse,
    status_code=status.HTTP_201_CREATED,
)
def request_return(
    order_id: int,
    request_data: ReturnRequestCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(UserRole.CUSTOMER)),
):
    order = (
        db.query(Order)
        .filter(Order.id == order_id, Order.user_id == current_user.id)
        .first()
    )

    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Order not found",
        )
    
    # In this mock system, "delivered" might be stored in order_status, but our create order sets it to "pending".
    # For testing, we might assume order_status can be anything, but requirement says:
    # "Allow return only if: Order status = Delivered, Within return window (e.g., 7 days)"
    if order.order_status.lower() != "delivered":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Return can only be requested for delivered orders.",
        )
    
    # Check return window (7 days)
    if order.created_at < datetime.utcnow() - timedelta(days=7):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Return window has expired (7 days).",
        )
        
    # Check if a return request already exists
    existing_request = (
        db.query(ReturnRequest)
        .filter(ReturnRequest.order_id == order_id)
        .first()
    )
    if existing_request:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Return request already exists for this order.",
        )

    # Create ReturnRequest
    return_request = ReturnRequest(
        order_id=order.id,
        user_id=current_user.id,
        reason=request_data.reason,
        comment=request_data.comment,
        status="pending",
    )
    db.add(return_request)
    
    # Update order status
    order.order_status = "Return Requested"
    
    db.commit()
    db.refresh(return_request)
    
    return return_request