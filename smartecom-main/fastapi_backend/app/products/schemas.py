from decimal import Decimal
from typing import Optional, List, Any

from pydantic import BaseModel, ConfigDict


# ============================================================
# PRODUCT RESPONSE
# ============================================================

class ProductResponse(BaseModel):
    id: int
    name: str
    description: Optional[str] = None
    category: str
    price: Decimal
    stock: int
    popularity: int
    images: Optional[Any] = None

    model_config = ConfigDict(from_attributes=True)


# ============================================================
# PRODUCT CREATE
# ============================================================

class ProductCreate(BaseModel):
    name: str
    description: Optional[str] = None
    category: str
    price: Decimal
    stock: int = 0
    popularity: int = 0
    images: Optional[Any] = None


# ============================================================
# PRODUCT UPDATE
# ============================================================

class ProductUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    category: Optional[str] = None
    price: Optional[Decimal] = None
    stock: Optional[int] = None
    popularity: Optional[int] = None
    images: Optional[Any] = None