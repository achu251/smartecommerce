from pydantic import BaseModel, conint
from typing import Optional
from datetime import datetime

class ReviewBase(BaseModel):
    rating: conint(ge=1, le=5)
    comment: Optional[str] = None

class ReviewCreate(ReviewBase):
    product_id: int

class ReviewOut(ReviewBase):
    id: int
    user_id: int
    product_id: int
    status: str
    created_at: datetime
    
    class Config:
        from_attributes = True
