from pydantic import BaseModel
from datetime import datetime
from typing import Optional


class InitiatePaymentRequest(BaseModel):
    order_id: int
    gateway: str = "razorpay"


class VerifyPaymentRequest(BaseModel):
    order_id: int
    gateway: str = "razorpay"
    gateway_payment_id: str
    gateway_order_id: str
    signature: Optional[str] = None


class PaymentBase(BaseModel):
    order_id: int
    gateway: str
    gateway_payment_id: Optional[str] = None
    gateway_order_id: Optional[str] = None
    amount: float
    currency: str = "INR"
    status: str = "initiated"
    method: Optional[str] = None


class PaymentOut(PaymentBase):
    id: int
    uid: str
    gateway_response: Optional[dict] = None
    paid_at: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True


class RefundBase(BaseModel):
    payment_id: int
    amount: float
    reason: Optional[str] = None


class RefundCreate(RefundBase):
    pass


class RefundOut(RefundBase):
    id: int
    uid: str
    gateway_refund_id: Optional[str] = None
    status: str
    processed_at: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True