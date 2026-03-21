from sqlalchemy import String, Boolean, BigInteger, Numeric, Text, ForeignKey, Index
from sqlalchemy.orm import Mapped, mapped_column, relationship
from db.base import Base
from db.mixins import TimestampMixin, UidMixin
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from modules.users.models import User


class Review(Base, UidMixin, TimestampMixin):
    __tablename__ = "reviews"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    product_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("products.id"))
    user_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("users.id"))
    order_id: Mapped[int | None] = mapped_column(BigInteger, ForeignKey("orders.id"), nullable=True)
    rating: Mapped[int] = mapped_column(BigInteger)
    title: Mapped[str | None] = mapped_column(String(255))
    body: Mapped[str | None] = mapped_column(Text)
    is_verified: Mapped[bool] = mapped_column(Boolean, default=False)
    is_approved: Mapped[bool] = mapped_column(Boolean, default=False)
    helpful_count: Mapped[int] = mapped_column(BigInteger, default=0)

    # Relationships - using string references to avoid circular imports
    images: Mapped[list["ReviewImage"]] = relationship("ReviewImage", back_populates="review", cascade="all, delete-orphan")
    user: Mapped["User"] = relationship(back_populates="reviews")


class ReviewImage(Base, UidMixin):
    __tablename__ = "review_images"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    review_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("reviews.id"))
    url: Mapped[str] = mapped_column(String(1000))

    # Relationships - using string references to avoid circular imports
    review: Mapped["Review"] = relationship("Review", back_populates="images")