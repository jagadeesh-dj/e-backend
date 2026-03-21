from sqlalchemy import String, Boolean, BigInteger, ForeignKey, Index, JSON
from sqlalchemy.orm import Mapped, mapped_column, relationship
from db.base import Base
from db.mixins import TimestampMixin, UidMixin
from typing import TYPE_CHECKING
import enum


class NotificationType(str, enum.Enum):
    ORDER_PLACED = "order_placed"
    ORDER_SHIPPED = "order_shipped"
    ORDER_DELIVERED = "order_delivered"
    ORDER_CANCELLED = "order_cancelled"
    RETURN_REQUESTED = "return_requested"
    RETURN_APPROVED = "return_approved"
    PAYMENT_SUCCESS = "payment_success"
    PAYMENT_FAILED = "payment_failed"
    REVIEW_REMINDER = "review_reminder"
    WISHLIST_PRICE_DROP = "wishlist_price_drop"
    BACK_IN_STOCK = "back_in_stock"
    PROMOTIONAL = "promotional"
    SYSTEM = "system"


class Notification(Base, UidMixin, TimestampMixin):
    __tablename__ = "notifications"

    __table_args__ = (
        Index('idx_user_notification', 'user_id', 'is_read'),
    )

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("users.id"))
    type: Mapped[str] = mapped_column(String(50))
    title: Mapped[str] = mapped_column(String(255))
    message: Mapped[str] = mapped_column(String(1000))
    data: Mapped[dict | None] = mapped_column(JSON)
    is_read: Mapped[bool] = mapped_column(Boolean, default=False)
    read_at: Mapped[str | None] = mapped_column(String(100))
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)


class NotificationPreference(Base, UidMixin, TimestampMixin):
    __tablename__ = "notification_preferences"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("users.id"), unique=True)
    email_order: Mapped[bool] = mapped_column(Boolean, default=True)
    email_promotional: Mapped[bool] = mapped_column(Boolean, default=True)
    email_back_in_stock: Mapped[bool] = mapped_column(Boolean, default=True)
    push_order: Mapped[bool] = mapped_column(Boolean, default=True)
    push_promotional: Mapped[bool] = mapped_column(Boolean, default=False)
    sms_order: Mapped[bool] = mapped_column(Boolean, default=True)
    sms_promotional: Mapped[bool] = mapped_column(Boolean, default=False)


class Subscriber(Base, UidMixin, TimestampMixin):
    __tablename__ = "subscribers"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    email: Mapped[str] = mapped_column(String(255), unique=True)
    name: Mapped[str | None] = mapped_column(String(100))
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    subscribed_at: Mapped[str] = mapped_column(String(100))
    unsubscribed_at: Mapped[str | None] = mapped_column(String(100))
