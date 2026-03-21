from __future__ import annotations

import enum
from sqlalchemy import (
    String, Boolean, BigInteger, Numeric, Text,
    JSON, ForeignKey, Index, UniqueConstraint, Enum as SAEnum
)
from sqlalchemy.orm import Mapped, mapped_column, relationship
from db.base import Base
from db.mixins import TimestampMixin, SoftDeleteMixin, UidMixin
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from modules.inventory.models import Inventory
    from modules.categories.models import Category
    from modules.customizations.models import CustomizationTemplate
    from modules.orders.models import WishlistItem


# ─────────────────────────────────────────────
# Enums
# ─────────────────────────────────────────────

class ProductType(str, enum.Enum):
    SIMPLE       = "simple"        # plain product, no variants
    VARIABLE     = "variable"      # has size/color/weight variants
    CUSTOMIZABLE = "customizable"  # personalized (mug, t-shirt, cake text)
    BUNDLE       = "bundle"        # hamper / combo
    DIGITAL      = "digital"       # e-gift card, printable
    SERVICE      = "service"       # experiences, subscriptions

class RelationType(str, enum.Enum):
    CROSS_SELL   = "cross_sell"
    UP_SELL      = "up_sell"
    SIMILAR      = "similar"
    FREQUENTLY_BOUGHT = "frequently_bought"

class AttributeType(str, enum.Enum):
    TEXT    = "text"
    NUMBER  = "number"
    BOOLEAN = "boolean"
    ENUM    = "enum"
    COLOR   = "color"


# ─────────────────────────────────────────────
# Brand
# ─────────────────────────────────────────────

class Brand(Base, UidMixin, TimestampMixin):
    __tablename__ = "brands"

    __table_args__ = (
        Index("idx_brand_slug", "slug"),
        Index("idx_brand_is_active", "is_active"),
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

    products: Mapped[list["Product"]] = relationship("Product", back_populates="brand_rel")


# ─────────────────────────────────────────────
# Product
# ─────────────────────────────────────────────

class Product(Base, UidMixin, TimestampMixin, SoftDeleteMixin):
    __tablename__ = "products"

    __table_args__ = (
        Index("idx_product_category_active", "category_id", "is_active"),
        Index("idx_product_brand_active",    "brand_id",    "is_active"),
        Index("idx_product_type",            "product_type"),
        Index("idx_product_slug",            "slug"),
        Index("idx_product_featured",        "is_featured", "is_active"),
    )

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)

    # ── Foreign Keys ──────────────────────────
    category_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("categories.id"), nullable=False)
    brand_id: Mapped[int | None] = mapped_column(BigInteger, ForeignKey("brands.id"), nullable=True)

    # ── Core Info ─────────────────────────────
    product_type: Mapped[ProductType] = mapped_column(SAEnum(ProductType), nullable=False, default=ProductType.SIMPLE)
    name: Mapped[str] = mapped_column(String(500), nullable=False)
    slug: Mapped[str] = mapped_column(String(500), unique=True, nullable=False)
    description: Mapped[str | None] = mapped_column(Text)
    short_desc: Mapped[str | None] = mapped_column(String(500))
    sku: Mapped[str | None] = mapped_column(String(100), unique=True)

    # ── Pricing ───────────────────────────────
    base_price: Mapped[float] = mapped_column(Numeric(12, 2), nullable=False)
    sale_price: Mapped[float | None] = mapped_column(Numeric(12, 2))
    cost_price: Mapped[float | None] = mapped_column(Numeric(12, 2))
    currency: Mapped[str] = mapped_column(String(3), default="INR")
    tax_rate: Mapped[float] = mapped_column(Numeric(5, 2), default=18.00)

    # ── Physical Properties ───────────────────
    weight_grams: Mapped[int | None] = mapped_column(BigInteger)
    length_mm: Mapped[int | None] = mapped_column(BigInteger)     # for packaging/shipping calc
    width_mm: Mapped[int | None] = mapped_column(BigInteger)
    height_mm: Mapped[int | None] = mapped_column(BigInteger)

    # ── Perishable Flags (flowers/cakes) ──────
    is_perishable: Mapped[bool] = mapped_column(Boolean, default=False)
    shelf_life_days: Mapped[int | None] = mapped_column(BigInteger)

    # ── Gift / Occasion Metadata (JSON arrays) ─
    occasions: Mapped[dict | None] = mapped_column(JSON)        # ["birthday","anniversary"]
    recipient_types: Mapped[dict | None] = mapped_column(JSON)  # ["him","her","kids"]
    age_groups: Mapped[dict | None] = mapped_column(JSON)       # ["18-25","26-35"]

    # ── Flags ─────────────────────────────────
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    is_featured: Mapped[bool] = mapped_column(Boolean, default=False)
    is_customizable: Mapped[bool] = mapped_column(Boolean, default=False)

    # ── SEO ───────────────────────────────────
    meta_title: Mapped[str | None] = mapped_column(String(255))
    meta_desc: Mapped[str | None] = mapped_column(String(500))

    # ── Ratings (denormalized for read speed) ─
    rating_avg: Mapped[float] = mapped_column(Numeric(3, 2), default=0.00)
    rating_count: Mapped[int] = mapped_column(BigInteger, default=0)

    # ── Relationships ─────────────────────────
    category: Mapped["Category"] = relationship("Category", back_populates="products")
    brand_rel: Mapped["Brand | None"] = relationship("Brand", back_populates="products")

    images: Mapped[list["ProductImage"]] = relationship(
        "ProductImage", back_populates="product",
        cascade="all, delete-orphan",
        order_by="ProductImage.sort_order"
    )
    variants: Mapped[list["ProductVariant"]] = relationship(
        "ProductVariant", back_populates="product",
        cascade="all, delete-orphan"
    )
    attribute_assignments: Mapped[list["ProductAttributeAssignment"]] = relationship(
        "ProductAttributeAssignment", back_populates="product",
        cascade="all, delete-orphan"
    )
    tag_assignments: Mapped[list["ProductTagAssignment"]] = relationship(
        "ProductTagAssignment", back_populates="product",
        cascade="all, delete-orphan"
    )
    inventory: Mapped[list["Inventory"]] = relationship(
        "Inventory", back_populates="product"
    )
    customization_template: Mapped["CustomizationTemplate | None"] = relationship(
        "CustomizationTemplate", back_populates="product",
        uselist=False, cascade="all, delete-orphan"
    )
    delivery_options: Mapped[list["ProductDeliveryOption"]] = relationship(
        "ProductDeliveryOption", back_populates="product",
        cascade="all, delete-orphan"
    )
    bundle_items: Mapped[list["ProductBundleItem"]] = relationship(
        "ProductBundleItem", foreign_keys="ProductBundleItem.bundle_id",
        back_populates="bundle", cascade="all, delete-orphan"
    )
    wishlist_items: Mapped[list["WishlistItem"]] = relationship(
        "WishlistItem", back_populates="product"
    )
    related_from: Mapped[list["RelatedProduct"]] = relationship(
        "RelatedProduct", foreign_keys="RelatedProduct.product_id",
        back_populates="product", cascade="all, delete-orphan"
    )


# ─────────────────────────────────────────────
# Product Variant
# ─────────────────────────────────────────────

class ProductVariant(Base, UidMixin, TimestampMixin, SoftDeleteMixin):
    __tablename__ = "product_variants"

    __table_args__ = (
        Index("idx_variant_product_active", "product_id", "is_active"),
    )

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    product_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("products.id"), nullable=False)

    sku: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    name: Mapped[str | None] = mapped_column(String(200))          # e.g. "1kg Chocolate"
    # Stores the selected attribute values e.g. {"weight": "1kg", "flavor": "Chocolate"}
    attributes: Mapped[dict] = mapped_column(JSON, nullable=False)

    price: Mapped[float] = mapped_column(Numeric(12, 2), nullable=False)
    sale_price: Mapped[float | None] = mapped_column(Numeric(12, 2))

    weight_grams: Mapped[int | None] = mapped_column(BigInteger)   # variant-level override
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    is_default: Mapped[bool] = mapped_column(Boolean, default=False)
    sort_order: Mapped[int] = mapped_column(BigInteger, default=0)

    product: Mapped["Product"] = relationship("Product", back_populates="variants")
    images: Mapped[list["ProductImage"]] = relationship(
        "ProductImage", back_populates="variant",
        foreign_keys="ProductImage.variant_id"
    )
    inventory: Mapped[list["Inventory"]] = relationship(
        "Inventory", back_populates="variant"
    )


# ─────────────────────────────────────────────
# Product Image
# ─────────────────────────────────────────────

class ProductImage(Base, UidMixin, TimestampMixin):
    __tablename__ = "product_images"

    __table_args__ = (
        Index("idx_image_product_primary", "product_id", "is_primary"),
    )

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    product_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("products.id"), nullable=False)
    variant_id: Mapped[int | None] = mapped_column(BigInteger, ForeignKey("product_variants.id"), nullable=True)

    # Stores remote URL or base64 data URI
    url: Mapped[str] = mapped_column(Text, nullable=False)
    alt_text: Mapped[str | None] = mapped_column(String(255))
    is_primary: Mapped[bool] = mapped_column(Boolean, default=False)
    sort_order: Mapped[int] = mapped_column(BigInteger, default=0)

    product: Mapped["Product"] = relationship("Product", back_populates="images")
    variant: Mapped["ProductVariant | None"] = relationship(
        "ProductVariant", back_populates="images",
        foreign_keys=[variant_id]
    )


# ─────────────────────────────────────────────
# Attribute System (proper 3-table EAV)
# ─────────────────────────────────────────────

class ProductAttribute(Base, UidMixin, TimestampMixin):
    __tablename__ = "product_attributes"

    __table_args__ = (
        Index("idx_attribute_code", "code"),
        Index("idx_attribute_filterable", "is_filterable", "is_active"),
    )

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    code: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)   # "flower_type", "cake_weight"
    type: Mapped[AttributeType] = mapped_column(SAEnum(AttributeType), nullable=False)
    unit: Mapped[str | None] = mapped_column(String(30))      # "kg", "stems", "cm"
    is_filterable: Mapped[bool] = mapped_column(Boolean, default=False)
    is_required: Mapped[bool] = mapped_column(Boolean, default=False)
    sort_order: Mapped[int] = mapped_column(BigInteger, default=0)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)

    values: Mapped[list["ProductAttributeValue"]] = relationship(
        "ProductAttributeValue", back_populates="attribute",
        cascade="all, delete-orphan"
    )


class ProductAttributeValue(Base, UidMixin, TimestampMixin):
    __tablename__ = "product_attribute_values"

    __table_args__ = (
        UniqueConstraint("attribute_id", "slug", name="uq_attr_value_slug"),
    )

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    attribute_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("product_attributes.id"), nullable=False)
    value: Mapped[str] = mapped_column(String(100), nullable=False)
    slug: Mapped[str] = mapped_column(String(100), nullable=False)
    sort_order: Mapped[int] = mapped_column(BigInteger, default=0)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)

    attribute: Mapped["ProductAttribute"] = relationship("ProductAttribute", back_populates="values")


class ProductAttributeAssignment(Base, UidMixin, TimestampMixin):
    """Links a specific attribute+value to a product (product-level specs)."""
    __tablename__ = "product_attribute_assignments"

    __table_args__ = (
        UniqueConstraint("product_id", "attribute_id", name="uq_product_attribute"),
        Index("idx_paa_product", "product_id"),
    )

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    product_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("products.id"), nullable=False)
    attribute_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("product_attributes.id"), nullable=False)
    # For ENUM type: use value_id. For TEXT/NUMBER: use raw_value directly.
    value_id: Mapped[int | None] = mapped_column(BigInteger, ForeignKey("product_attribute_values.id"), nullable=True)
    raw_value: Mapped[str | None] = mapped_column(String(200))   # used for text/number types

    product: Mapped["Product"] = relationship("Product", back_populates="attribute_assignments")
    attribute: Mapped["ProductAttribute"] = relationship("ProductAttribute")
    value: Mapped["ProductAttributeValue | None"] = relationship("ProductAttributeValue")


# ─────────────────────────────────────────────
# Tag System (proper join table, replaces JSON tags)
# ─────────────────────────────────────────────

class ProductTag(Base, UidMixin, TimestampMixin):
    __tablename__ = "product_tags"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    slug: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)

    tag_assignments: Mapped[list["ProductTagAssignment"]] = relationship(
        "ProductTagAssignment", back_populates="tag",
        cascade="all, delete-orphan"
    )


class ProductTagAssignment(Base, UidMixin):
    """M2M: Product ↔ Tag"""
    __tablename__ = "product_tag_assignments"

    __table_args__ = (
        UniqueConstraint("product_id", "tag_id", name="uq_product_tag"),
        Index("idx_tag_assignment_product", "product_id"),
        Index("idx_tag_assignment_tag", "tag_id"),
    )

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    product_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("products.id"), nullable=False)
    tag_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("product_tags.id"), nullable=False)

    product: Mapped["Product"] = relationship("Product", back_populates="tag_assignments")
    tag: Mapped["ProductTag"] = relationship("ProductTag", back_populates="tag_assignments")


# ─────────────────────────────────────────────
# Delivery Options (same-day, midnight, express)
# ─────────────────────────────────────────────

class DeliveryType(str, enum.Enum):
    STANDARD  = "standard"
    SAME_DAY  = "same_day"
    MIDNIGHT  = "midnight"
    EXPRESS   = "express"
    NEXT_DAY  = "next_day"


class ProductDeliveryOption(Base, UidMixin, TimestampMixin):
    __tablename__ = "product_delivery_options"

    __table_args__ = (
        UniqueConstraint("product_id", "delivery_type", name="uq_product_delivery_type"),
    )

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    product_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("products.id"), nullable=False)
    delivery_type: Mapped[DeliveryType] = mapped_column(SAEnum(DeliveryType), nullable=False)
    extra_charge: Mapped[float] = mapped_column(Numeric(10, 2), default=0.00)
    cutoff_time: Mapped[str | None] = mapped_column(String(5))    # "14:00"
    is_available: Mapped[bool] = mapped_column(Boolean, default=True)

    product: Mapped["Product"] = relationship("Product", back_populates="delivery_options")


# ─────────────────────────────────────────────
# Bundle / Hamper Items
# ─────────────────────────────────────────────

class ProductBundleItem(Base, UidMixin, TimestampMixin):
    """Child items inside a BUNDLE type product (gift hampers, combos)."""
    __tablename__ = "product_bundle_items"

    __table_args__ = (
        UniqueConstraint("bundle_id", "item_id", name="uq_bundle_item"),
        Index("idx_bundle_id", "bundle_id"),
    )

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    bundle_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("products.id"), nullable=False)
    item_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("products.id"), nullable=False)
    quantity: Mapped[int] = mapped_column(BigInteger, default=1)
    override_price: Mapped[float | None] = mapped_column(Numeric(12, 2))  # price inside bundle

    bundle: Mapped["Product"] = relationship("Product", foreign_keys=[bundle_id], back_populates="bundle_items")
    item: Mapped["Product"] = relationship("Product", foreign_keys=[item_id])


# ─────────────────────────────────────────────
# Related Products
# ─────────────────────────────────────────────

class RelatedProduct(Base, UidMixin, TimestampMixin):
    __tablename__ = "related_products"

    __table_args__ = (
        UniqueConstraint("product_id", "related_product_id", name="uq_related_pair"),
        Index("idx_related_product_id", "product_id"),
    )

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    product_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("products.id"), nullable=False)
    related_product_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("products.id"), nullable=False)
    relation_type: Mapped[RelationType] = mapped_column(
        SAEnum(RelationType), default=RelationType.CROSS_SELL, nullable=False
    )

    product: Mapped["Product"] = relationship("Product", foreign_keys=[product_id], back_populates="related_from")
    related: Mapped["Product"] = relationship("Product", foreign_keys=[related_product_id])




# from sqlalchemy import String, Boolean, BigInteger, Numeric, Text, JSON, ForeignKey, Index
# from sqlalchemy.orm import Mapped, mapped_column, relationship
# from db.base import Base
# from db.mixins import TimestampMixin, SoftDeleteMixin, UidMixin, generate_short_uid
# from typing import TYPE_CHECKING

# if TYPE_CHECKING:
#     from modules.inventory.models import Inventory
#     from modules.categories.models import Category
#     from modules.customizations.models import CustomizationTemplate


# class Brand(Base, UidMixin, TimestampMixin):
#     __tablename__ = "brands"

#     __table_args__ = (
#         Index('idx_slug', 'slug'),
#     )

#     id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
#     name: Mapped[str] = mapped_column(String(200), unique=True)
#     slug: Mapped[str] = mapped_column(String(200), unique=True)
#     logo_url: Mapped[str | None] = mapped_column(String(500))
#     banner_url: Mapped[str | None] = mapped_column(String(500))
#     description: Mapped[str | None] = mapped_column(Text)
#     website: Mapped[str | None] = mapped_column(String(255))
#     is_active: Mapped[bool] = mapped_column(Boolean, default=True)
#     sort_order: Mapped[int] = mapped_column(BigInteger, default=0)


# class Product(Base, UidMixin, TimestampMixin, SoftDeleteMixin):
#     __tablename__ = "products"

#     id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
#     category_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("categories.id"))
#     name: Mapped[str] = mapped_column(String(500))
#     slug: Mapped[str] = mapped_column(String(500), unique=True)
#     description: Mapped[str | None] = mapped_column(Text)
#     short_desc: Mapped[str | None] = mapped_column(String(500))
#     sku: Mapped[str | None] = mapped_column(String(100), unique=True)
#     base_price: Mapped[float] = mapped_column(Numeric(12, 2))
#     sale_price: Mapped[float | None] = mapped_column(Numeric(12, 2))
#     cost_price: Mapped[float | None] = mapped_column(Numeric(12, 2))
#     currency: Mapped[str] = mapped_column(String(3), default="INR")
#     tax_rate: Mapped[float] = mapped_column(Numeric(5, 2), default=18.00)
#     weight_grams: Mapped[int | None] = mapped_column(BigInteger)
#     brand: Mapped[str | None] = mapped_column(String(200))
#     tags: Mapped[dict | None] = mapped_column(JSON)
#     meta_title: Mapped[str | None] = mapped_column(String(255))
#     meta_desc: Mapped[str | None] = mapped_column(String(500))
#     is_active: Mapped[bool] = mapped_column(Boolean, default=True)
#     is_featured: Mapped[bool] = mapped_column(Boolean, default=False)
#     is_customizable: Mapped[bool] = mapped_column(Boolean, default=False)
#     rating_avg: Mapped[float] = mapped_column(Numeric(3, 2), default=0.00)
#     rating_count: Mapped[int] = mapped_column(BigInteger, default=0)

#     # Relationships - using string references to avoid circular imports
#     images: Mapped[list["ProductImage"]] = relationship("ProductImage", back_populates="product", cascade="all, delete-orphan")
#     variants: Mapped[list["ProductVariant"]] = relationship("ProductVariant", back_populates="product", cascade="all, delete-orphan")
#     inventory: Mapped[list["Inventory"]] = relationship("Inventory", back_populates="product")
#     category: Mapped["Category"] = relationship(back_populates="products")
#     customization_template: Mapped["CustomizationTemplate"] = relationship(
#         "CustomizationTemplate", back_populates="product", uselist=False, cascade="all, delete-orphan"
#     )
#     wishlist_items: Mapped[list["WishlistItem"]] = relationship("WishlistItem", back_populates="product")


# class ProductVariant(Base, UidMixin, TimestampMixin):
#     __tablename__ = "product_variants"

#     id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
#     product_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("products.id"))
#     sku: Mapped[str] = mapped_column(String(100), unique=True)
#     attributes: Mapped[dict] = mapped_column(JSON)
#     price: Mapped[float] = mapped_column(Numeric(12, 2))
#     sale_price: Mapped[float | None] = mapped_column(Numeric(12, 2))
#     is_active: Mapped[bool] = mapped_column(Boolean, default=True)

#     # Relationships - using string references to avoid circular imports
#     product: Mapped["Product"] = relationship("Product", back_populates="variants")


# class ProductImage(Base, UidMixin):
#     __tablename__ = "product_images"

#     id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
#     product_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("products.id"))
#     variant_id: Mapped[int | None] = mapped_column(BigInteger, ForeignKey("product_variants.id"), nullable=True)
#     # Stores either a remote URL or a data URI base64 image payload.
#     url: Mapped[str] = mapped_column(Text)
#     alt_text: Mapped[str | None] = mapped_column(String(255))
#     is_primary: Mapped[bool] = mapped_column(Boolean, default=False)
#     sort_order: Mapped[int] = mapped_column(BigInteger, default=0)

#     # Relationships - using string references to avoid circular imports
#     product: Mapped["Product"] = relationship("Product", back_populates="images")


# class ProductAttribute(Base, UidMixin, TimestampMixin):
#     __tablename__ = "product_attributes"

#     __table_args__ = (
#         Index('idx_attribute_code', 'code'),
#     )

#     id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
#     name: Mapped[str] = mapped_column(String(100))
#     code: Mapped[str] = mapped_column(String(50), unique=True)
#     type: Mapped[str] = mapped_column(String(20))
#     is_filterable: Mapped[bool] = mapped_column(Boolean, default=False)
#     is_required: Mapped[bool] = mapped_column(Boolean, default=False)
#     sort_order: Mapped[int] = mapped_column(BigInteger, default=0)
#     is_active: Mapped[bool] = mapped_column(Boolean, default=True)

#     values: Mapped[list["ProductAttributeValue"]] = relationship("ProductAttributeValue", back_populates="attribute", cascade="all, delete-orphan")


# class ProductAttributeValue(Base, UidMixin, TimestampMixin):
#     __tablename__ = "product_attribute_values"

#     id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
#     attribute_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("product_attributes.id"))
#     value: Mapped[str] = mapped_column(String(100))
#     slug: Mapped[str] = mapped_column(String(100))
#     is_active: Mapped[bool] = mapped_column(Boolean, default=True)

#     attribute: Mapped["ProductAttribute"] = relationship("ProductAttribute", back_populates="values")


# class ProductAttributeAssignment(Base, UidMixin, TimestampMixin):
#     __tablename__ = "product_attribute_assignments"

#     id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
#     product_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("products.id"))
#     attribute_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("product_attributes.id"))
#     value_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("product_attribute_values.id"))
#     value: Mapped[str] = mapped_column(String(200))


# class ProductTag(Base, UidMixin, TimestampMixin):
#     __tablename__ = "product_tags"

#     id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
#     name: Mapped[str] = mapped_column(String(100), unique=True)
#     slug: Mapped[str] = mapped_column(String(100), unique=True)
#     is_active: Mapped[bool] = mapped_column(Boolean, default=True)


# class RelatedProduct(Base, UidMixin, TimestampMixin):
#     __tablename__ = "related_products"

#     id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
#     product_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("products.id"))
#     related_product_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("products.id"))
#     relation_type: Mapped[str] = mapped_column(String(50), default="cross_sell")





