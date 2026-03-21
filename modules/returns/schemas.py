from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class ReturnItemBase(BaseModel):
    order_item_id: int
    product_id: int
    variant_id: Optional[int] = None
    quantity: int
    unit_price: float
    total_amount: float
    reason: Optional[str] = None
    condition: Optional[str] = None


class ReturnItemCreate(ReturnItemBase):
    pass


class ReturnItemOut(ReturnItemBase):
    id: int
    uid: str
    return_request_id: int
    created_at: datetime

    class Config:
        from_attributes = True


class ReturnRequestBase(BaseModel):
    order_id: int
    reason: str
    description: Optional[str] = None
    pickup_address: Optional[str] = None
    pickup_date: Optional[str] = None
    pickup_time_slot: Optional[str] = None


class ReturnRequestCreate(ReturnRequestBase):
    items: list[ReturnItemCreate]


class ReturnRequestUpdate(BaseModel):
    uid: Optional[str] = None
    status: Optional[str] = None
    pickup_address: Optional[str] = None
    pickup_date: Optional[str] = None
    pickup_time_slot: Optional[str] = None
    refund_amount: Optional[float] = None
    refund_method: Optional[str] = None
    refund_reference: Optional[str] = None
    admin_notes: Optional[str] = None
    is_active: Optional[bool] = None


class ReturnRequestOut(BaseModel):
    id: int
    uid: str
    return_number: str
    order_id: int
    user_id: int
    reason: str
    description: Optional[str] = None
    status: str
    pickup_address: Optional[str] = None
    pickup_date: Optional[str] = None
    pickup_time_slot: Optional[str] = None
    refund_amount: float
    refund_method: Optional[str] = None
    refund_reference: Optional[str] = None
    admin_notes: Optional[str] = None
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True
