from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict


class OrderItemResponse(BaseModel):
    id: int
    product_id: int
    product_name: str
    quantity: int
    price: Decimal
    subtotal: Decimal

    model_config = ConfigDict(
        from_attributes=True
    )


class OrderResponse(BaseModel):
    id: int
    user_id: int
    total_amount: Decimal
    order_status: str
    created_at: datetime
    items: list[OrderItemResponse]

    model_config = ConfigDict(
        from_attributes=True
    )


class CheckoutResponse(BaseModel):
    session_url: str
    order_id: int

class ReturnRequestCreate(BaseModel):
    reason: str
    comment: str | None = None

class ReturnRequestResponse(BaseModel):
    id: int
    order_id: int
    user_id: int
    reason: str
    comment: str | None = None
    status: str
    created_at: datetime

    model_config = ConfigDict(
        from_attributes=True
    )