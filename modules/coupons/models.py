from sqlalchemy import String, BigInteger, Numeric, ForeignKey, Index, Enum, Boolean
from sqlalchemy.orm import Mapped, mapped_column, relationship
from db.base import Base
from db.mixins import TimestampMixin, UidMixin
from typing import TYPE_CHECKING
import enum


class CouponType(str, enum.Enum):
    PERCENTAGE = "percentage"
    FIXED = "fixed"
    FREE_SHIPPING = "free_shipping"


class Coupon(Base, UidMixin, TimestampMixin):
    __tablename__ = "coupons"

    __table_args__ = (
        Index('idx_code', 'code'),
    )

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    code: Mapped[str] = mapped_column(String(50), unique=True)
    type: Mapped[CouponType] = mapped_column(Enum(CouponType))
    value: Mapped[float] = mapped_column(Numeric(10, 2))
    min_order_amount: Mapped[float] = mapped_column(Numeric(12, 2), default=0)
    max_discount: Mapped[float | None] = mapped_column(Numeric(12, 2))
    usage_limit: Mapped[int | None] = mapped_column(BigInteger)
    usage_count: Mapped[int] = mapped_column(BigInteger, default=0)
    per_user_limit: Mapped[int] = mapped_column(BigInteger, default=1)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    starts_at: Mapped[str] = mapped_column(String(100))
    expires_at: Mapped[str] = mapped_column(String(100))

    # Relationships
    usages: Mapped[list["CouponUsage"]] = relationship("CouponUsage", back_populates="coupon", cascade="all, delete-orphan")


class CouponUsage(Base, UidMixin, TimestampMixin):
    __tablename__ = "coupon_usages"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    coupon_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("coupons.id"))
    user_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("users.id"))
    order_id: Mapped[int | None] = mapped_column(BigInteger, ForeignKey("orders.id"), nullable=True)

    # Relationships
    coupon: Mapped["Coupon"] = relationship("Coupon", back_populates="usages")