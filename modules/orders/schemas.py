from pydantic import BaseModel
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
    name: str
    images: list[ProductImageOut] = []

    class Config:
        from_attributes = True


class OrderItemBase(BaseModel):
    product_id: int
    variant_id: Optional[int] = None
    product_name: str
    product: Optional[ProductCardOut] = None
    variant_attrs: Optional[dict] = None
    quantity: int
    unit_price: float
    tax_rate: Optional[float] = 0
    total_price: float
    customization_data: Optional[dict] = None


class OrderItemCreate(OrderItemBase):
    pass


class OrderItemOut(OrderItemBase):
    id: int
    order_id: int

    class Config:
        from_attributes = True


class OrderTrackingBase(BaseModel):
    status: str
    description: Optional[str] = None
    location: Optional[str] = None


class OrderTrackingCreate(OrderTrackingBase):
    pass


class OrderTrackingOut(OrderTrackingBase):
    id: int
    order_id: int
    created_at: datetime

    class Config:
        from_attributes = True


class AddressSchema(BaseModel):
    full_name: str
    phone: str
    address_line1: str
    address_line2: Optional[str] = None
    city: str
    state: str
    postal_code: str
    country: str = "IN"


class OrderCreate(BaseModel):
    address_id: int
    payment_method: str = "razorpay"


class OrderBase(BaseModel):
    order_number: str
    user_id: int
    status: str
    payment_status: str
    shipping_address: dict
    subtotal: float
    discount_amount: float
    shipping_charge: float
    tax_amount: float
    total_amount: float
    currency: str = "INR"


class OrderOut(OrderBase):
    id: int
    items: list[OrderItemOut] = []
    tracking: list[OrderTrackingOut] = []
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class OrderListOut(BaseModel):
    items: list[OrderOut]
    total: int
    page: int
    page_size: int


class CancelOrderRequest(BaseModel):
    reason: str