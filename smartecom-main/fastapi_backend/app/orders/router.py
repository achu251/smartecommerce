import stripe
from decimal import Decimal

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.db.models import User, Product, Cart, Order, OrderItem, Payment
from app.core.config import (
    STRIPE_SECRET_KEY,
    STRIPE_CURRENCY,
    STRIPE_SUCCESS_URL,
    STRIPE_CANCEL_URL,
)

stripe.api_key = STRIPE_SECRET_KEY
from app.auth.router import require_role
from app.auth.roles import UserRole
from app.orders.schemas import OrderResponse, CheckoutResponse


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