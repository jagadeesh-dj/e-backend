from pydantic import BaseModel
from datetime import datetime
from typing import Optional


class ReviewBase(BaseModel):
    rating: int
    title: Optional[str] = None
    body: Optional[str] = None


class ReviewCreate(ReviewBase):
    pass


class ReviewUpdate(BaseModel):
    uid: Optional[str] = None
    rating: Optional[int] = None
    title: Optional[str] = None
    body: Optional[str] = None


class ReviewOut(ReviewBase):
    id: int
    uid: str
    product_id: int
    user_id: int
    is_verified: bool
    is_approved: bool
    helpful_count: int
    created_at: datetime

    class Config:
        from_attributes = True