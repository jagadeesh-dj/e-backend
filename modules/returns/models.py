from sqlalchemy import String, Boolean, BigInteger, Numeric, Text, ForeignKey, Index, Enum
from sqlalchemy.orm import Mapped, mapped_column, relationship
from db.base import Base
from db.mixins import TimestampMixin, UidMixin
from typing import TYPE_CHECKING
import enum


class ReturnStatus(str, enum.Enum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    PICKUP_SCHEDULED = "pickup_scheduled"
    PICKUP_COMPLETED = "pickup_completed"
    REFUND_INITIATED = "refund_initiated"
    REFUNDED = "refunded"
    COMPLETED = "completed"


class ReturnReason(str, enum.Enum):
    DEFECTIVE = "defective"
    WRONG_ITEM = "wrong_item"
    NOT_AS_DESCRIBED = "not_as_described"
    NO_LONGER_NEED = "no_longer_need"
    BETTER_PRICE = "better_price"
    DID_NOT_ARRIVE = "did_not_arrive"
    OTHER = "other"


class ReturnRequest(Base, UidMixin, TimestampMixin):
    __tablename__ = "return_requests"

    __table_args__ = (
        Index('idx_user_return', 'user_id'),
        Index('idx_order_return', 'order_id'),
    )

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    return_number: Mapped[str] = mapped_column(String(50), unique=True)
    order_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("orders.id"))
    user_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("users.id"))
    reason: Mapped[ReturnReason] = mapped_column(Enum(ReturnReason))
    description: Mapped[str | None] = mapped_column(Text)
    status: Mapped[ReturnStatus] = mapped_column(Enum(ReturnStatus), default=ReturnStatus.PENDING)
    pickup_address: Mapped[str | None] = mapped_column(String(500))
    pickup_date: Mapped[str | None] = mapped_column(String(100))
    pickup_time_slot: Mapped[str | None] = mapped_column(String(100))
    refund_amount: Mapped[float] = mapped_column(Numeric(12, 2))
    refund_method: Mapped[str | None] = mapped_column(String(50))
    refund_reference: Mapped[str | None] = mapped_column(String(255))
    admin_notes: Mapped[str | None] = mapped_column(Text)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)

    items: Mapped[list["ReturnItem"]] = relationship("ReturnItem", back_populates="return_request", cascade="all, delete-orphan")


class ReturnItem(Base, UidMixin, TimestampMixin):
    __tablename__ = "return_items"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    return_request_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("return_requests.id"))
    order_item_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("order_items.id"))
    product_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("products.id"))
    variant_id: Mapped[int | None] = mapped_column(BigInteger, ForeignKey("product_variants.id"), nullable=True)
    quantity: Mapped[int] = mapped_column(BigInteger)
    unit_price: Mapped[float] = mapped_column(Numeric(12, 2))
    total_amount: Mapped[float] = mapped_column(Numeric(12, 2))
    reason: Mapped[str | None] = mapped_column(String(255))
    condition: Mapped[str | None] = mapped_column(String(100))

    return_request: Mapped["ReturnRequest"] = relationship("ReturnRequest", back_populates="items")
