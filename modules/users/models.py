from sqlalchemy import String, Boolean, BigInteger, ForeignKey, Index, DateTime, Enum, Text, Date
from sqlalchemy.orm import Mapped, mapped_column, relationship
from db.base import Base
from db.mixins import TimestampMixin, SoftDeleteMixin
from typing import TYPE_CHECKING
import enum

if TYPE_CHECKING:
    from modules.auth.models import RefreshToken
    from modules.orders.models import Order
    from modules.cart.models import Cart
    from modules.wishlist.models import Wishlist
    from modules.reviews.models import Review


class UserRole(str, enum.Enum):
    BUYERS = "buyers"
    ADMIN = 'admin'
    SUPERADMIN = "superadmin"
    VENDOR = "vendor"


class AddressType(str, enum.Enum):
    SHIPPING = "shipping"
    BILLING = "billing"

class Gender(str, enum.Enum):
    MALE = "male"
    FEMALE = "female"
    OTHERS = "others"

class Address(Base, TimestampMixin):
    __tablename__ = "addresses"

    __table_args__ = (
        Index('idx_user_address_type', 'user_id', 'address_type'),
    )

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    uid: Mapped[str] = mapped_column(String(36), unique=True, index=True)
    user_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("users.id"))
    address_type: Mapped[str] = mapped_column(String(20), default="shipping")
    phone: Mapped[str] = mapped_column(String(20))
    alternate_phone: Mapped[str | None] = mapped_column(String(20))
    address_line1: Mapped[str] = mapped_column(String(500))
    address_line2: Mapped[str | None] = mapped_column(String(500))
    landmark: Mapped[str | None] = mapped_column(String(255))
    city: Mapped[str] = mapped_column(String(100))
    state: Mapped[str] = mapped_column(String(100))
    postal_code: Mapped[str] = mapped_column(String(20))
    country: Mapped[str] = mapped_column(String(100), default="India")
    is_default: Mapped[bool] = mapped_column(Boolean, default=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)

    user: Mapped["User"] = relationship("User", back_populates="addresses")


class User(Base, TimestampMixin, SoftDeleteMixin):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    uid: Mapped[str] = mapped_column(String(36), unique=True, index=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    phone: Mapped[str | None] = mapped_column(String(20), unique=True)
    hashed_password: Mapped[str] = mapped_column(String(255))
    first_name: Mapped[str] = mapped_column(String(100))
    last_name: Mapped[str] = mapped_column(String(100))
    avatar_url: Mapped[str | None] = mapped_column(String(500))
    role: Mapped[UserRole] = mapped_column(
        Enum(UserRole), default=UserRole.BUYERS
    )
    dob: Mapped[Date] = mapped_column(Date, nullable=True)
    bio: Mapped[str] = mapped_column(Text, nullable=True)
    gender: Mapped[str] = mapped_column(Enum(Gender), nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    is_verified: Mapped[bool] = mapped_column(Boolean, default=False)
    last_login_at: Mapped[DateTime | None] = mapped_column(DateTime, nullable=True)

    refresh_tokens: Mapped[list["RefreshToken"]] = relationship(back_populates="user")
    orders: Mapped[list["Order"]] = relationship(back_populates="user", viewonly=True)
    cart: Mapped["Cart"] = relationship(back_populates="user", uselist=False, viewonly=True)
    wishlist: Mapped["Wishlist"] = relationship(back_populates="user", uselist=False, viewonly=True)
    reviews: Mapped[list["Review"]] = relationship(back_populates="user", viewonly=True)
    addresses: Mapped[list["Address"]] = relationship(back_populates="user")
