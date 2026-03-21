from pydantic import BaseModel, field_validator
from datetime import datetime
from typing import Optional


class ProductImageOut(BaseModel):
    url: str
    alt_text: Optional[str] = None
    is_primary: Optional[bool] = False
    sort_order: Optional[int] = 0

    class Config:
        from_attributes = True


class ProductCardOut(BaseModel):
    id: int
    uid: str
    name: str
    slug: str
    short_desc: Optional[str] = None
    sku: Optional[str] = None
    base_price: float
    sale_price: Optional[float] = None
    currency: Optional[str] = "INR"
    brand: Optional[str] = None
    is_active: Optional[bool] = True
    rating_avg: float = 0.0
    rating_count: int = 0
    images: list[ProductImageOut] = []
    stock: Optional[int] = 0
    is_in_stock: Optional[bool] = True

    class Config:
        from_attributes = True


class CartItemBase(BaseModel):
    product_uid: Optional[str] = None
    product_id: Optional[int] = None
    variant_uid: Optional[str] = None
    variant_id: Optional[int] = None
    quantity: int
    unit_price: Optional[float] = None
    product: Optional[ProductCardOut] = None
    # Customization payload for print-on-demand items (user upload or brand design selection).
    customization: Optional[dict] = None

    @field_validator("customization", mode="before")
    @classmethod
    def _coerce_customization(cls, value):
        if value is None:
            return None
        if isinstance(value, dict):
            return value
        # When loading from ORM, `CartItem.customization` is a relationship object.
        rel_data = getattr(value, "data", None)
        if isinstance(rel_data, dict):
            return rel_data
        return None


class CartItemCreate(CartItemBase):
    pass


class CartItemUpdate(BaseModel):
    uid: Optional[str] = None
    quantity: int


class CartItemOut(CartItemBase):
    id: int
    uid: str
    cart_id: int
    created_at: datetime

    class Config:
        from_attributes = True


class CartBase(BaseModel):
    user_id: Optional[int] = None
    session_id: Optional[str] = None


class CartCreate(CartBase):
    pass


class CartOut(CartBase):
    id: int
    uid: str
    items: list[CartItemOut] = []
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class CartSummaryOut(BaseModel):
    cart_id: int | None = None
    item_count: int
    subtotal: float
    items: list[dict] = []

    class Config:
        from_attributes = True
