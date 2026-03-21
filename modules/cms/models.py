from sqlalchemy import String, Boolean, BigInteger, Text, ForeignKey, Index
from sqlalchemy.orm import Mapped, mapped_column, relationship
from db.base import Base
from db.mixins import TimestampMixin, UidMixin
import enum


class PageType(str, enum.Enum):
    CUSTOM = "custom"
    ABOUT_US = "about_us"
    CONTACT_US = "contact_us"
    TERMS = "terms"
    PRIVACY = "privacy"
    RETURN_POLICY = "return_policy"
    SHIPPING_INFO = "shipping_info"
    FAQ = "faq"


class Page(Base, UidMixin, TimestampMixin):
    __tablename__ = "pages"

    __table_args__ = (
        Index('idx_page_slug', 'slug'),
    )

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    title: Mapped[str] = mapped_column(String(255))
    slug: Mapped[str] = mapped_column(String(255), unique=True)
    content: Mapped[str] = mapped_column(Text)
    page_type: Mapped[str] = mapped_column(String(50), default="custom")
    meta_title: Mapped[str | None] = mapped_column(String(255))
    meta_desc: Mapped[str | None] = mapped_column(String(500))
    is_published: Mapped[bool] = mapped_column(Boolean, default=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    sort_order: Mapped[int] = mapped_column(BigInteger, default=0)


class Banner(Base, UidMixin, TimestampMixin):
    __tablename__ = "banners"

    __table_args__ = (
        Index('idx_banner_position', 'position'),
    )

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    title: Mapped[str] = mapped_column(String(255))
    subtitle: Mapped[str | None] = mapped_column(String(500))
    image_url: Mapped[str] = mapped_column(String(500))
    link_url: Mapped[str | None] = mapped_column(String(500))
    link_text: Mapped[str | None] = mapped_column(String(100))
    position: Mapped[str] = mapped_column(String(50))
    position_order: Mapped[int] = mapped_column(BigInteger, default=0)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    starts_at: Mapped[str | None] = mapped_column(String(100))
    ends_at: Mapped[str | None] = mapped_column(String(100))


class Menu(Base, UidMixin, TimestampMixin):
    __tablename__ = "menus"

    __table_args__ = (
        Index('idx_menu_location', 'location'),
    )

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(100))
    location: Mapped[str] = mapped_column(String(50))
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)

    items: Mapped[list["MenuItem"]] = relationship("MenuItem", back_populates="menu", cascade="all, delete-orphan")


class MenuItem(Base, UidMixin, TimestampMixin):
    __tablename__ = "menu_items"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    menu_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("menus.id"))
    parent_id: Mapped[int | None] = mapped_column(BigInteger, ForeignKey("menu_items.id"), nullable=True)
    title: Mapped[str] = mapped_column(String(100))
    url: Mapped[str] = mapped_column(String(500))
    icon: Mapped[str | None] = mapped_column(String(100))
    sort_order: Mapped[int] = mapped_column(BigInteger, default=0)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)

    menu: Mapped["Menu"] = relationship("Menu", back_populates="items")


class FAQCategory(Base, UidMixin, TimestampMixin):
    __tablename__ = "faq_categories"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(100))
    slug: Mapped[str] = mapped_column(String(100), unique=True)
    sort_order: Mapped[int] = mapped_column(BigInteger, default=0)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)

    faqs: Mapped[list["FAQ"]] = relationship("FAQ", back_populates="category", cascade="all, delete-orphan")


class FAQ(Base, UidMixin, TimestampMixin):
    __tablename__ = "faqs"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    category_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("faq_categories.id"))
    question: Mapped[str] = mapped_column(String(500))
    answer: Mapped[str] = mapped_column(Text)
    sort_order: Mapped[int] = mapped_column(BigInteger, default=0)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)

    category: Mapped["FAQCategory"] = relationship("FAQCategory", back_populates="faqs")
