from sqlalchemy import String, Boolean, BigInteger, Numeric, ForeignKey, Index
from sqlalchemy.orm import Mapped, mapped_column, relationship
from db.base import Base
from db.mixins import TimestampMixin
from typing import TYPE_CHECKING
import enum


class ShippingMethodType(str, enum.Enum):
    STANDARD = "standard"
    EXPRESS = "express"
    NEXT_DAY = "next_day"
    PICKUP = "pickup"


class ShippingZone(Base, TimestampMixin):
    __tablename__ = "shipping_zones"

    __table_args__ = (
        Index('idx_zone_name', 'name'),
    )

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(100))
    countries: Mapped[list] = mapped_column(default=[])
    states: Mapped[list] = mapped_column(default=[])
    postal_codes: Mapped[list] = mapped_column(default=[])
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    sort_order: Mapped[int] = mapped_column(BigInteger, default=0)


class ShippingMethod(Base, TimestampMixin):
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


class ShippingRate(Base, TimestampMixin):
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
