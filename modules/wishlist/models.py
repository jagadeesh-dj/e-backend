from sqlalchemy import String, Boolean, Integer, Numeric, ForeignKey, Index, UniqueConstraint, BigInteger
from sqlalchemy.orm import Mapped, mapped_column, relationship
from db.base import Base
from db.mixins import TimestampMixin, UidMixin
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from modules.users.models import User


class Wishlist(Base, UidMixin, TimestampMixin):
    __tablename__ = "wishlists"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("users.id"))

    # Relationships - using string references to avoid circular imports
    items: Mapped[list["WishlistItem"]] = relationship("WishlistItem", back_populates="wishlist", cascade="all, delete-orphan")
    user: Mapped["User"] = relationship(back_populates="wishlist")


class WishlistItem(Base, UidMixin, TimestampMixin):
    __tablename__ = "wishlist_items"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    wishlist_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("wishlists.id"))
    product_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("products.id"))

    # Relationships - using string references to avoid circular imports
    wishlist: Mapped["Wishlist"] = relationship("Wishlist", back_populates="items")
    product: Mapped["Product"] = relationship("Product", back_populates="wishlist_items")