from sqlalchemy import String, BigInteger, ForeignKey, Index, Boolean
from sqlalchemy.orm import Mapped, mapped_column, relationship
from db.base import Base
from db.mixins import TimestampMixin, UidMixin


class RecentlyViewed(Base, UidMixin, TimestampMixin):
    __tablename__ = "recently_viewed"

    __table_args__ = (
        Index('idx_user_recent', 'user_id', 'viewed_at'),
    )

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("users.id"), nullable=True)
    session_id: Mapped[str | None] = mapped_column(String(100), nullable=True)
    product_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("products.id"))
    viewed_at: Mapped[str] = mapped_column(String(100))


class CompareList(Base, UidMixin, TimestampMixin):
    __tablename__ = "compare_lists"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("users.id"), nullable=True)
    session_id: Mapped[str | None] = mapped_column(String(100), nullable=True)

    items: Mapped[list["CompareItem"]] = relationship("CompareItem", back_populates="compare_list", cascade="all, delete-orphan")


class CompareItem(Base, UidMixin, TimestampMixin):
    __tablename__ = "compare_items"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    compare_list_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("compare_lists.id"))
    product_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("products.id"))

    compare_list: Mapped["CompareList"] = relationship("CompareList", back_populates="items")


class ProductQuestion(Base, UidMixin, TimestampMixin):
    __tablename__ = "product_questions"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    product_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("products.id"))
    user_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("users.id"))
    question: Mapped[str] = mapped_column(String(1000))
    answer: Mapped[str | None] = mapped_column(String(2000))
    answered_by: Mapped[int | None] = mapped_column(BigInteger, ForeignKey("users.id"))
    is_approved: Mapped[bool] = mapped_column(Boolean, default=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)


class ProductNotify(Base, UidMixin, TimestampMixin):
    __tablename__ = "product_notifies"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    product_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("products.id"))
    user_id: Mapped[int | None] = mapped_column(BigInteger, ForeignKey("users.id"), nullable=True)
    email: Mapped[str] = mapped_column(String(255))
    is_notified: Mapped[bool] = mapped_column(Boolean, default=False)
    notified_at: Mapped[str | None] = mapped_column(String(100))
