from sqlalchemy import String, Boolean, BigInteger, Numeric, Text, JSON, ForeignKey, Index
from sqlalchemy.orm import Mapped, mapped_column, relationship
from db.base import Base
from db.mixins import TimestampMixin, SoftDeleteMixin
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from modules.inventory.models import Inventory
    from modules.categories.models import Category
    from modules.customizations.models import CustomizationTemplate


class Brand(Base, TimestampMixin):
    __tablename__ = "brands"

    __table_args__ = (
        Index('idx_slug', 'slug'),
    )

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(200), unique=True)
    slug: Mapped[str] = mapped_column(String(200), unique=True)
    logo_url: Mapped[str | None] = mapped_column(String(500))
    banner_url: Mapped[str | None] = mapped_column(String(500))
    description: Mapped[str | None] = mapped_column(Text)
    website: Mapped[str | None] = mapped_column(String(255))
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    sort_order: Mapped[int] = mapped_column(BigInteger, default=0)


class Product(Base, TimestampMixin, SoftDeleteMixin):
    __tablename__ = "products"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    uid: Mapped[str] = mapped_column(String(36), unique=True)
    category_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("categories.id"))
    name: Mapped[str] = mapped_column(String(500))
    slug: Mapped[str] = mapped_column(String(500), unique=True)
    description: Mapped[str | None] = mapped_column(Text)
    short_desc: Mapped[str | None] = mapped_column(String(500))
    sku: Mapped[str | None] = mapped_column(String(100), unique=True)
    base_price: Mapped[float] = mapped_column(Numeric(12, 2))
    sale_price: Mapped[float | None] = mapped_column(Numeric(12, 2))
    cost_price: Mapped[float | None] = mapped_column(Numeric(12, 2))
    currency: Mapped[str] = mapped_column(String(3), default="INR")
    tax_rate: Mapped[float] = mapped_column(Numeric(5, 2), default=18.00)
    weight_grams: Mapped[int | None] = mapped_column(BigInteger)
    brand: Mapped[str | None] = mapped_column(String(200))
    tags: Mapped[dict | None] = mapped_column(JSON)
    meta_title: Mapped[str | None] = mapped_column(String(255))
    meta_desc: Mapped[str | None] = mapped_column(String(500))
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    is_featured: Mapped[bool] = mapped_column(Boolean, default=False)
    is_customizable: Mapped[bool] = mapped_column(Boolean, default=False)
    rating_avg: Mapped[float] = mapped_column(Numeric(3, 2), default=0.00)
    rating_count: Mapped[int] = mapped_column(BigInteger, default=0)

    # Relationships - using string references to avoid circular imports
    images: Mapped[list["ProductImage"]] = relationship("ProductImage", back_populates="product", cascade="all, delete-orphan")
    variants: Mapped[list["ProductVariant"]] = relationship("ProductVariant", back_populates="product", cascade="all, delete-orphan")
    inventory: Mapped[list["Inventory"]] = relationship("Inventory", back_populates="product")
    category: Mapped["Category"] = relationship(back_populates="products")
    customization_template: Mapped["CustomizationTemplate"] = relationship(
        "CustomizationTemplate", back_populates="product", uselist=False, cascade="all, delete-orphan"
    )


class ProductVariant(Base, TimestampMixin):
    __tablename__ = "product_variants"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    product_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("products.id"))
    sku: Mapped[str] = mapped_column(String(100), unique=True)
    attributes: Mapped[dict] = mapped_column(JSON)
    price: Mapped[float] = mapped_column(Numeric(12, 2))
    sale_price: Mapped[float | None] = mapped_column(Numeric(12, 2))
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)

    # Relationships - using string references to avoid circular imports
    product: Mapped["Product"] = relationship("Product", back_populates="variants")


class ProductImage(Base):
    __tablename__ = "product_images"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    product_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("products.id"))
    variant_id: Mapped[int | None] = mapped_column(BigInteger, ForeignKey("product_variants.id"), nullable=True)
    # Stores either a remote URL or a data URI base64 image payload.
    url: Mapped[str] = mapped_column(Text)
    alt_text: Mapped[str | None] = mapped_column(String(255))
    is_primary: Mapped[bool] = mapped_column(Boolean, default=False)
    sort_order: Mapped[int] = mapped_column(BigInteger, default=0)

    # Relationships - using string references to avoid circular imports
    product: Mapped["Product"] = relationship("Product", back_populates="images")


class ProductAttribute(Base, TimestampMixin):
    __tablename__ = "product_attributes"

    __table_args__ = (
        Index('idx_attribute_code', 'code'),
    )

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(100))
    code: Mapped[str] = mapped_column(String(50), unique=True)
    type: Mapped[str] = mapped_column(String(20))
    is_filterable: Mapped[bool] = mapped_column(Boolean, default=False)
    is_required: Mapped[bool] = mapped_column(Boolean, default=False)
    sort_order: Mapped[int] = mapped_column(BigInteger, default=0)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)

    values: Mapped[list["ProductAttributeValue"]] = relationship("ProductAttributeValue", back_populates="attribute", cascade="all, delete-orphan")


class ProductAttributeValue(Base, TimestampMixin):
    __tablename__ = "product_attribute_values"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    attribute_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("product_attributes.id"))
    value: Mapped[str] = mapped_column(String(100))
    slug: Mapped[str] = mapped_column(String(100))
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)

    attribute: Mapped["ProductAttribute"] = relationship("ProductAttribute", back_populates="values")


class ProductAttributeAssignment(Base, TimestampMixin):
    __tablename__ = "product_attribute_assignments"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    product_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("products.id"))
    attribute_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("product_attributes.id"))
    value_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("product_attribute_values.id"))
    value: Mapped[str] = mapped_column(String(200))


class ProductTag(Base, TimestampMixin):
    __tablename__ = "product_tags"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(100), unique=True)
    slug: Mapped[str] = mapped_column(String(100), unique=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)


class RelatedProduct(Base, TimestampMixin):
    __tablename__ = "related_products"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    product_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("products.id"))
    related_product_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("products.id"))
    relation_type: Mapped[str] = mapped_column(String(50), default="cross_sell")
