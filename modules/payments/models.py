from sqlalchemy import String, BigInteger, Numeric, ForeignKey, Index, Enum, JSON
from sqlalchemy.orm import Mapped, mapped_column, relationship
from db.base import Base
from db.mixins import TimestampMixin, UidMixin
from typing import TYPE_CHECKING
import enum


class PaymentStatus(str, enum.Enum):
    INITIATED = "initiated"
    SUCCESS = "success"
    FAILED = "failed"
    REFUNDED = "refunded"


class PaymentGateway(str, enum.Enum):
    STRIPE = "stripe"
    RAZORPAY = "razorpay"
    COD = "cod"


class RefundStatus(str, enum.Enum):
    PENDING = "pending"
    PROCESSED = "processed"
    FAILED = "failed"


class Payment(Base, UidMixin, TimestampMixin):
    __tablename__ = "payments"

    __table_args__ = (
        Index('idx_order_id', 'order_id'),
        Index('idx_gateway_payment_id', 'gateway_payment_id'),
    )

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    order_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("orders.id"))
    gateway: Mapped[PaymentGateway] = mapped_column(Enum(PaymentGateway))
    gateway_payment_id: Mapped[str | None] = mapped_column(String(255))
    gateway_order_id: Mapped[str | None] = mapped_column(String(255))
    amount: Mapped[float] = mapped_column(Numeric(12, 2))
    currency: Mapped[str] = mapped_column(String(3), default="INR")
    status: Mapped[PaymentStatus] = mapped_column(Enum(PaymentStatus), default=PaymentStatus.INITIATED)
    method: Mapped[str | None] = mapped_column(String(50))
    gateway_response: Mapped[dict | None] = mapped_column(JSON)
    paid_at: Mapped[str | None] = mapped_column(String(100))

    # Relationships
    refunds: Mapped[list["Refund"]] = relationship("Refund", back_populates="payment", cascade="all, delete-orphan")


class Refund(Base, UidMixin, TimestampMixin):
    __tablename__ = "refunds"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    payment_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("payments.id"))
    amount: Mapped[float] = mapped_column(Numeric(12, 2))
    reason: Mapped[str | None] = mapped_column(String(500))
    gateway_refund_id: Mapped[str | None] = mapped_column(String(255))
    status: Mapped[RefundStatus] = mapped_column(Enum(RefundStatus), default=RefundStatus.PENDING)
    processed_at: Mapped[str | None] = mapped_column(String(100))

    # Relationships
    payment: Mapped["Payment"] = relationship("Payment", back_populates="refunds")