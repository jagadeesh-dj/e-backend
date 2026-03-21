from __future__ import annotations
import enum
from sqlalchemy import (
    String, Boolean, BigInteger, Numeric, Text,
    JSON, ForeignKey, Index, Enum as SAEnum
)
from sqlalchemy.orm import Mapped, mapped_column, relationship
from db.base import Base
from db.mixins import TimestampMixin, SoftDeleteMixin, UidMixin
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from modules.users.models import User
    from modules.products.models import Product, ProductVariant
    from modules.customizations.models import CustomizationOrder
    from modules.payments.models import Payment
    from modules.shipping.models import Shipment
    from modules.returns.models import ReturnRequest
    from modules.coupons.models import Coupon

class OrderStatus(str, enum.Enum):
    PENDING        = "pending"
    CONFIRMED      = "confirmed"
    PROCESSING     = "processing"
    PACKED         = "packed"
    SHIPPED        = "shipped"
    OUT_FOR_DELIVERY = "out_for_delivery"
    DELIVERED      = "delivered"
    CANCELLED      = "cancelled"
    REFUNDED       = "refunded"
    FAILED         = "failed"

class PaymentStatus(str, enum.Enum):
    PENDING   = "pending"
    PAID      = "paid"
    FAILED    = "failed"
    REFUNDED  = "refunded"
    PARTIAL   = "partial"

class Order(Base, UidMixin, TimestampMixin):
    __tablename__ = "orders"
    __table_args__ = (
        Index("idx_order_user", "user_id"),
        Index("idx_order_status", "status"),
        Index("idx_order_payment_status", "payment_status"),
    )

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("users.id"), nullable=False)
    coupon_id: Mapped[int | None] = mapped_column(BigInteger, ForeignKey("coupons.id"), nullable=True)

    order_number: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    status: Mapped[OrderStatus] = mapped_column(SAEnum(OrderStatus), default=OrderStatus.PENDING)
    payment_status: Mapped[PaymentStatus] = mapped_column(SAEnum(PaymentStatus), default=PaymentStatus.PENDING)

    # Pricing
    subtotal: Mapped[float] = mapped_column(Numeric(12, 2), nullable=False)
    discount_amount: Mapped[float] = mapped_column(Numeric(12, 2), default=0.00)
    shipping_charge: Mapped[float] = mapped_column(Numeric(12, 2), default=0.00)
    tax_amount: Mapped[float] = mapped_column(Numeric(12, 2), default=0.00)
    total_amount: Mapped[float] = mapped_column(Numeric(12, 2), nullable=False)
    currency: Mapped[str] = mapped_column(String(3), default="INR")

    # Address (snapshot at time of order)
    shipping_name: Mapped[str] = mapped_column(String(200))
    shipping_phone: Mapped[str] = mapped_column(String(20))
    shipping_address_line1: Mapped[str] = mapped_column(String(500))
    shipping_address_line2: Mapped[str | None] = mapped_column(String(500))
    shipping_city: Mapped[str] = mapped_column(String(100))
    shipping_state: Mapped[str] = mapped_column(String(100))
    shipping_pincode: Mapped[str] = mapped_column(String(10))
    shipping_country: Mapped[str] = mapped_column(String(100), default="India")

    # Gift/occasion metadata
    gift_message: Mapped[str | None] = mapped_column(Text)
    is_gift: Mapped[bool] = mapped_column(Boolean, default=False)
    delivery_date: Mapped[str | None] = mapped_column(String(20))
    delivery_time_slot: Mapped[str | None] = mapped_column(String(50))

    notes: Mapped[str | None] = mapped_column(Text)
    ip_address: Mapped[str | None] = mapped_column(String(45))

    # Relationships
    items: Mapped[list["OrderItem"]] = relationship("OrderItem", back_populates="order", cascade="all, delete-orphan")
    tracking: Mapped[list["OrderTracking"]] = relationship("OrderTracking", back_populates="order", cascade="all, delete-orphan")
    user: Mapped["User"] = relationship(back_populates="orders")
    payments: Mapped[list["Payment"]] = relationship("Payment", back_populates="order")
    shipments: Mapped[list["Shipment"]] = relationship("Shipment", back_populates="order")
    return_requests: Mapped[list["ReturnRequest"]] = relationship("ReturnRequest", back_populates="order")
    coupon: Mapped["Coupon | None"] = relationship("Coupon")


class OrderItem(Base, UidMixin, TimestampMixin):
    __tablename__ = "order_items"
    __table_args__ = (Index("idx_order_item_order", "order_id"),)

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    order_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("orders.id"), nullable=False)
    product_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("products.id"), nullable=False)
    variant_id: Mapped[int | None] = mapped_column(BigInteger, ForeignKey("product_variants.id"), nullable=True)

    # Snapshot at time of order
    product_name: Mapped[str] = mapped_column(String(500))
    product_sku: Mapped[str | None] = mapped_column(String(100))
    variant_name: Mapped[str | None] = mapped_column(String(200))
    image_url: Mapped[str | None] = mapped_column(String(500))

    quantity: Mapped[int] = mapped_column(BigInteger, nullable=False)
    unit_price: Mapped[float] = mapped_column(Numeric(12, 2), nullable=False)
    sale_price: Mapped[float | None] = mapped_column(Numeric(12, 2))
    total_price: Mapped[float] = mapped_column(Numeric(12, 2), nullable=False)
    tax_rate: Mapped[float] = mapped_column(Numeric(5, 2), default=0.00)
    is_customized: Mapped[bool] = mapped_column(Boolean, default=False)

    order: Mapped["Order"] = relationship("Order", back_populates="items")
    product: Mapped["Product"] = relationship("Product")
    variant: Mapped["ProductVariant | None"] = relationship("ProductVariant")
    customization: Mapped["CustomizationOrder | None"] = relationship(
        "CustomizationOrder", back_populates="order_item", uselist=False
    )


class OrderTracking(Base, UidMixin, TimestampMixin):
    __tablename__ = "order_tracking"
    __table_args__ = (Index("idx_tracking_order", "order_id"),)

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    order_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("orders.id"), nullable=False)
    status: Mapped[OrderStatus] = mapped_column(SAEnum(OrderStatus), nullable=False)
    message: Mapped[str | None] = mapped_column(Text)
    updated_by: Mapped[str | None] = mapped_column(String(100))  # admin uid or "system"

    order: Mapped["Order"] = relationship("Order", back_populates="tracking")


class WishlistItem(Base, UidMixin, TimestampMixin):
    __tablename__ = "wishlist_items"
    __table_args__ = (
        Index("idx_wishlist_user", "user_id"),
    )

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("users.id"), nullable=False)
    product_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("products.id"), nullable=False)
    variant_id: Mapped[int | None] = mapped_column(BigInteger, ForeignKey("product_variants.id"), nullable=True)

    user: Mapped["User"] = relationship("User", back_populates="wishlist_items")
    product: Mapped["Product"] = relationship("Product", back_populates="wishlist_items")
