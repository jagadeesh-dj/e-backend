from pydantic import BaseModel
from datetime import datetime
from typing import Optional


class ProductSummaryOut(BaseModel):
    id: int
    uid: str
    name: str
    image_url: Optional[str] = None
    price: Optional[float] = None

    class Config:
        from_attributes = True


class WishlistItemBase(BaseModel):
    product_id: int
    product_uid: Optional[str] = None
    product: Optional[ProductSummaryOut] = None


class WishlistItemCreate(WishlistItemBase):
    pass


class WishlistItemOut(WishlistItemBase):
    id: int
    uid: str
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
    uid: str
    items: list[WishlistItemOut] = []
    created_at: datetime | None = None

    class Config:
        from_attributes = True