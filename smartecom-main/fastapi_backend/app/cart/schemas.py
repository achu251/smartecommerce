from decimal import Decimal

from pydantic import BaseModel, Field


# ============================================================
# ADD TO CART
# ============================================================

class CartAddRequest(BaseModel):
    product_id: int
    quantity: int = Field(default=1, ge=1)


# ============================================================
# UPDATE CART
# ============================================================

class CartUpdateRequest(BaseModel):
    cart_id: int
    quantity: int = Field(ge=1)


# ============================================================
# REMOVE FROM CART
# ============================================================

class CartRemoveRequest(BaseModel):
    cart_id: int


# ============================================================
# CART ITEM RESPONSE
# ============================================================

class CartItemResponse(BaseModel):
    id: int
    product_id: int
    product_name: str
    price: Decimal
    quantity: int
    item_total: Decimal
    image: str | None = None


# ============================================================
# CART RESPONSE
# ============================================================

class CartResponse(BaseModel):
    items: list[CartItemResponse]

    total_items: int
    cart_total: Decimal

    tax: Decimal
    grand_total: Decimal