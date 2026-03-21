from pydantic import BaseModel
from datetime import datetime
from typing import Optional


class CouponBase(BaseModel):
    code: str
    type: str
    value: float
    min_order_amount: Optional[float] = 0
    max_discount: Optional[float] = None
    usage_limit: Optional[int] = None
    per_user_limit: Optional[int] = 1
    is_active: Optional[bool] = True
    starts_at: str
    expires_at: str


class CouponCreate(CouponBase):
    pass


class CouponUpdate(BaseModel):
    uid: Optional[str] = None
    code: Optional[str] = None
    type: Optional[str] = None
    value: Optional[float] = None
    min_order_amount: Optional[float] = None
    max_discount: Optional[float] = None
    usage_limit: Optional[int] = None
    per_user_limit: Optional[int] = None
    is_active: Optional[bool] = None
    starts_at: Optional[str] = None
    expires_at: Optional[str] = None


class CouponOut(CouponBase):
    id: int
    uid: str
    usage_count: int
    created_at: datetime

    class Config:
        from_attributes = True


class ValidateCouponRequest(BaseModel):
    code: str


class ApplyCouponRequest(BaseModel):
    code: str