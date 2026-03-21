from sqlalchemy import String, Boolean, BigInteger, Numeric, ForeignKey, Index, JSON
from sqlalchemy.orm import Mapped, mapped_column, relationship
from db.base import Base
from db.mixins import TimestampMixin, UidMixin
from typing import TYPE_CHECKING
import enum


class ShippingMethodType(str, enum.Enum):
    STANDARD = "standard"
    EXPRESS = "express"
    NEXT_DAY = "next_day"
    PICKUP = "pickup"


class ShippingZone(Base, UidMixin, TimestampMixin):
    __tablename__ = "shipping_zones"

    __table_args__ = (
        Index('idx_zone_name', 'name'),
    )

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(100))
    countries: Mapped[dict | None] = mapped_column(JSON, default=list)
    states: Mapped[dict | None] = mapped_column(JSON, default=list)
    postal_codes: Mapped[dict | None] = mapped_column(JSON, default=list)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    sort_order: Mapped[int] = mapped_column(BigInteger, default=0)


class ShippingMethod(Base, UidMixin, TimestampMixin):
    __tablename__ = "shipping_methods"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(100))
    carrier: Mapped[str | None] = mapped_column(String(100))
    description: Mapped[str | None] = mapped_column(String(500))
    method_type: Mapped[str] = mapped_column(String(50), default="standard")
    estimated_days: Mapped[str | None] = mapped_column(String(50))
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    is_free: Mapped[bool] = mapped_column(Boolean, default=False)
    free_shipping_min_amount: Mapped[float | None] = mapped_column(Numeric(12, 2))

    rates: Mapped[list["ShippingRate"]] = relationship("ShippingRate", back_populates="method", cascade="all, delete-orphan")


class ShippingRate(Base, UidMixin, TimestampMixin):
    __tablename__ = "shipping_rates"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    zone_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("shipping_zones.id"))
    method_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("shipping_methods.id"))
    
    min_weight: Mapped[float] = mapped_column(Numeric(10, 2), default=0)
    max_weight: Mapped[float | None] = mapped_column(Numeric(10, 2))
    min_order_amount: Mapped[float] = mapped_column(Numeric(12, 2), default=0)
    max_order_amount: Mapped[float | None] = mapped_column(Numeric(12, 2))
    
    price: Mapped[float] = mapped_column(Numeric(12, 2))
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)

    zone: Mapped["ShippingZone"] = relationship("ShippingZone")
    method: Mapped["ShippingMethod"] = relationship("ShippingMethod", back_populates="rates")
