from pydantic import BaseModel
from datetime import datetime
from typing import Optional


class WishlistItemBase(BaseModel):
    product_id: int


class WishlistItemCreate(WishlistItemBase):
    pass


class WishlistItemOut(WishlistItemBase):
    id: int
    wishlist_id: int
    created_at: datetime

    class Config:
        from_attributes = True


class WishlistBase(BaseModel):
    user_id: int


class WishlistCreate(WishlistBase):
    pass


class WishlistOut(WishlistBase):
    id: int
    items: list[WishlistItemOut] = []
    created_at: datetime | None = None

    class Config:
        from_attributes = True