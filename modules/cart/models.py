from sqlalchemy import String, Boolean, BigInteger, Numeric, ForeignKey, Index, JSON
from sqlalchemy.orm import Mapped, mapped_column, relationship
from db.base import Base
from db.mixins import TimestampMixin, UidMixin
from typing import TYPE_CHECKING, Optional

if TYPE_CHECKING:
    from modules.users.models import User


class Cart(Base, UidMixin, TimestampMixin):
    __tablename__ = "carts"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    user_id: Mapped[int | None] = mapped_column(BigInteger, ForeignKey("users.id"), nullable=True)
    session_id: Mapped[str | None] = mapped_column(String(100), nullable=True)
    coupon_id: Mapped[int | None] = mapped_column(BigInteger, ForeignKey("coupons.id"), nullable=True)
    expires_at: Mapped[str | None] = mapped_column(String(100), nullable=True)

    # Relationships - using string references to avoid circular imports
    items: Mapped[list["CartItem"]] = relationship("CartItem", back_populates="cart", cascade="all, delete-orphan")
    user: Mapped["User"] = relationship(back_populates="cart")


class CartItem(Base, UidMixin, TimestampMixin):
    __tablename__ = "cart_items"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    cart_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("carts.id"))
    product_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("products.id"))
    variant_id: Mapped[int | None] = mapped_column(BigInteger, ForeignKey("product_variants.id"), nullable=True)
    quantity: Mapped[int] = mapped_column(BigInteger, default=1)
    unit_price: Mapped[float] = mapped_column(Numeric(12, 2))

    # Relationships - using string references to avoid circular imports
    cart: Mapped["Cart"] = relationship("Cart", back_populates="items")
    customization: Mapped[Optional["CartItemCustomization"]] = relationship(
        "CartItemCustomization",
        back_populates="cart_item",
        cascade="all, delete-orphan",
        uselist=False,
    )


class CartItemCustomization(Base, UidMixin, TimestampMixin):
    __tablename__ = "cart_item_customizations"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    cart_item_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("cart_items.id", ondelete="CASCADE"), unique=True, nullable=False
    )
    data: Mapped[dict] = mapped_column(JSON)

    cart_item: Mapped["CartItem"] = relationship("CartItem", back_populates="customization")
