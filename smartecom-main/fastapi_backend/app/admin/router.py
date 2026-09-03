from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

import stripe

from app.db.database import get_db
from app.db.models import (
    ReturnRequest,
    Order,
    OrderItem,
    Payment,
    Product,
    User,
)


from app.auth.roles import UserRole
from app.auth.router import require_role
from app.orders.schemas import ReturnRequestResponse
from app.notifications.services import create_and_send_notification
from app.core.config import STRIPE_SECRET_KEY


router = APIRouter(
    prefix="/admin",
    tags=["Admin Returns"],
)

stripe.api_key = STRIPE_SECRET_KEY


# ============================================================
# GET ALL RETURN REQUESTS
# ============================================================

@router.get(
    "/returns",
    response_model=list[ReturnRequestResponse],
)
def get_all_returns(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(UserRole.ADMIN)),
):
    return (
        db.query(ReturnRequest)
        .order_by(ReturnRequest.created_at.desc())
        .all()
    )


@router.post(
    "/returns/{return_id}/approve",
    response_model=ReturnRequestResponse,
)
def approve_return(
    return_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(UserRole.ADMIN)),
):
    return_request = (
        db.query(ReturnRequest)
        .filter(ReturnRequest.id == return_id)
        .first()
    )

    if not return_request:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Return request not found",
        )

    if return_request.status.lower() != "pending":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Return request is already {return_request.status}",
        )

    order = (
        db.query(Order)
        .filter(Order.id == return_request.order_id)
        .first()
    )

    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Order not found",
        )

    # --------------------------------------------------------
    # 1. Mark return as Returned
    # --------------------------------------------------------

    return_request.status = "Returned"
    order.order_status = "Returned"

    # --------------------------------------------------------
    # 2. Restore product stock
    # --------------------------------------------------------

    order_items = (
        db.query(OrderItem)
        .filter(OrderItem.order_id == order.id)
        .all()
    )

    for item in order_items:
        product = (
            db.query(Product)
            .filter(Product.id == item.product_id)
            .first()
        )

        if product:
            product.stock += item.quantity

    db.commit()

    # --------------------------------------------------------
    # 3. Return approval notification
    # --------------------------------------------------------

    create_and_send_notification(
        db=db,
        user_id=return_request.user_id,
        notification_type="Return approved",
        message=(
            f"Your return request #{return_request.id} for "
            f"order #{order.id} has been approved. "
            f"The returned products have been received."
        ),
    )

    # --------------------------------------------------------
    # 4. Find payment
    # --------------------------------------------------------

    payment = (
        db.query(Payment)
        .filter(Payment.order_id == order.id)
        .order_by(Payment.id.desc())
        .first()
    )

    if not payment:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Payment record not found for this order",
        )

    # --------------------------------------------------------
    # 5. Stripe refund
    # --------------------------------------------------------

    if payment.status.lower() != "refunded":

        if not payment.transaction_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Stripe transaction ID not found",
            )

        try:
            # transaction_id contains Stripe Checkout Session ID
            session = stripe.checkout.Session.retrieve(
                payment.transaction_id
            )

            payment_intent_id = session.payment_intent

            if not payment_intent_id:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Stripe payment intent not found",
                )

            refund = stripe.Refund.create(
                payment_intent=payment_intent_id,
                metadata={
                    "order_id": str(order.id),
                    "return_request_id": str(return_request.id),
                },
            )

            if refund.status != "succeeded":
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=(
                        f"Stripe refund was not successful: "
                        f"{refund.status}"
                    ),
                )

            payment.status = "refunded"

        except stripe.error.StripeError as e:
            db.rollback()

            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Stripe refund failed: {str(e)}",
            )

    # --------------------------------------------------------
    # 6. Refund completed → Refunded
    # --------------------------------------------------------

    return_request.status = "Refunded"
    order.order_status = "Refunded"

    db.commit()
    db.refresh(return_request)

    # --------------------------------------------------------
    # 7. Refund completed notification
    # --------------------------------------------------------

    create_and_send_notification(
        db=db,
        user_id=return_request.user_id,
        notification_type="Refund completed",
        message=(
            f"Your refund for order #{order.id} has been "
            f"completed successfully."
        ),
    )

    return return_request

@router.post(
    "/returns/{return_id}/reject",
    response_model=ReturnRequestResponse,
)
def reject_return(
    return_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(UserRole.ADMIN)),
):
    return_request = (
        db.query(ReturnRequest)
        .filter(ReturnRequest.id == return_id)
        .first()
    )

    if not return_request:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Return request not found",
        )

    if return_request.status.lower() != "pending":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Return request is already {return_request.status}",
        )

    order = (
        db.query(Order)
        .filter(Order.id == return_request.order_id)
        .first()
    )

    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Order not found",
        )

    # --------------------------------------------------------
    # 1. Mark return as Rejected
    # --------------------------------------------------------

    return_request.status = "Rejected"
    
    db.commit()
    db.refresh(return_request)

    # --------------------------------------------------------
    # 2. Return rejection notification
    # --------------------------------------------------------

    create_and_send_notification(
        db=db,
        user_id=return_request.user_id,
        notification_type="Return rejected",
        message=(
            f"Your return request #{return_request.id} for "
            f"order #{order.id} has been rejected."
        ),
    )

    return return_request

