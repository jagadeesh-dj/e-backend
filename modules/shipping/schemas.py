from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class ShippingZoneBase(BaseModel):
    name: str
    countries: list = []
    states: list = []
    postal_codes: list = []
    is_active: Optional[bool] = True
    sort_order: Optional[int] = 0


class ShippingZoneCreate(ShippingZoneBase):
    pass


class ShippingZoneUpdate(BaseModel):
    uid: Optional[str] = None
    name: Optional[str] = None
    countries: Optional[list] = None
    states: Optional[list] = None
    postal_codes: Optional[list] = None
    is_active: Optional[bool] = None
    sort_order: Optional[int] = None


class ShippingZoneOut(ShippingZoneBase):
    id: int
    uid: str
    created_at: datetime

    class Config:
        from_attributes = True


class ShippingMethodBase(BaseModel):
    name: str
    carrier: Optional[str] = None
    description: Optional[str] = None
    method_type: str = "standard"
    estimated_days: Optional[str] = None
    is_active: Optional[bool] = True
    is_free: Optional[bool] = False
    free_shipping_min_amount: Optional[float] = None


class ShippingMethodCreate(ShippingMethodBase):
    pass


class ShippingMethodUpdate(BaseModel):
    uid: Optional[str] = None
    name: Optional[str] = None
    carrier: Optional[str] = None
    description: Optional[str] = None
    method_type: Optional[str] = None
    estimated_days: Optional[str] = None
    is_active: Optional[bool] = None
    is_free: Optional[bool] = None
    free_shipping_min_amount: Optional[float] = None


class ShippingMethodOut(ShippingMethodBase):
    id: int
    uid: str
    created_at: datetime

    class Config:
        from_attributes = True


class ShippingRateBase(BaseModel):
    zone_id: int
    method_id: int
    min_weight: float = 0
    max_weight: Optional[float] = None
    min_order_amount: float = 0
    max_order_amount: Optional[float] = None
    price: float
    is_active: Optional[bool] = True


class ShippingRateCreate(ShippingRateBase):
    pass


class ShippingRateUpdate(BaseModel):
    uid: Optional[str] = None
    zone_id: Optional[int] = None
    method_id: Optional[int] = None
    min_weight: Optional[float] = None
    max_weight: Optional[float] = None
    min_order_amount: Optional[float] = None
    max_order_amount: Optional[float] = None
    price: Optional[float] = None
    is_active: Optional[bool] = None


class ShippingRateOut(ShippingRateBase):
    id: int
    uid: str
    created_at: datetime

    class Config:
        from_attributes = True
