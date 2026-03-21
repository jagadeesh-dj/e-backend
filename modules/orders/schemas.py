from __future__ import annotations
from pydantic import BaseModel, field_validator
from typing import Optional, List
from modules.orders.models import OrderStatus, PaymentStatus

class OrderItemCreate(BaseModel):
    product_id: int
    variant_id: Optional[int] = None
    quantity: int
    is_customized: bool = False
    customization_values: Optional[dict] = None

class OrderCreate(BaseModel):
    coupon_code: Optional[str] = None
    shipping_name: str
    shipping_phone: str
    shipping_address_line1: str
    shipping_address_line2: Optional[str] = None
    shipping_city: str
    shipping_state: str
    shipping_pincode: str
    shipping_country: str = "India"
    is_gift: bool = False
    gift_message: Optional[str] = None
    delivery_date: Optional[str] = None
    delivery_time_slot: Optional[str] = None
    notes: Optional[str] = None
    items: List[OrderItemCreate]

class OrderStatusUpdate(BaseModel):
    status: OrderStatus
    message: Optional[str] = None

class OrderItemOut(BaseModel):
    id: int
    uid: str
    product_id: int
    variant_id: Optional[int]
    product_name: str
    product_sku: Optional[str]
    variant_name: Optional[str]
    image_url: Optional[str]
    quantity: int
    unit_price: float
    sale_price: Optional[float]
    total_price: float
    is_customized: bool
    model_config = {"from_attributes": True}

class OrderTrackingOut(BaseModel):
    id: int
    status: OrderStatus
    message: Optional[str]
    created_at: str
    model_config = {"from_attributes": True}

class OrderOut(BaseModel):
    id: int
    uid: str
    order_number: str
    status: OrderStatus
    payment_status: PaymentStatus
    subtotal: float
    discount_amount: float
    shipping_charge: float
    tax_amount: float
    total_amount: float
    currency: str
    shipping_name: str
    shipping_phone: str
    shipping_address_line1: str
    shipping_city: str
    shipping_state: str
    shipping_pincode: str
    is_gift: bool
    gift_message: Optional[str]
    delivery_date: Optional[str]
    items: List[OrderItemOut] = []
    tracking: List[OrderTrackingOut] = []
    model_config = {"from_attributes": True}

class OrderListOut(BaseModel):
    items: List[OrderOut]
    total: int
    page: int
    page_size: int
    total_pages: int
    has_next: bool
    has_prev: bool
