"""
Customization models for customizable gift products.

Entities:
- CustomizationTemplate  – defines what can be customized on a product
- CustomizationField     – a single editable field (text, image, color, font)
- CustomizationOption    – predefined choice for a field
- PrintArea              – spatial region on the product
- DesignLayer            – z-ordered layer within a print area
- UserCustomization      – a user's saved customization
- CustomizationAsset     – uploaded file linked to a user customization
- OrderCustomization     – frozen snapshot attached to an order item
"""

from sqlalchemy import (
    String,
    Boolean,
    BigInteger,
    Integer,
    Numeric,
    Text,
    JSON,
    ForeignKey,
    Index,
    Enum,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship
from db.base import Base
from db.mixins import TimestampMixin, SoftDeleteMixin
from typing import TYPE_CHECKING, Optional
import enum

if TYPE_CHECKING:
    from modules.products.models import Product
    from modules.orders.models import OrderItem


# ── Enums ────────────────────────────────────────────────────────────────────

class FieldType(str, enum.Enum):
    TEXT = "text"
    IMAGE = "image"
    COLOR = "color"
    FONT_SELECT = "font_select"
    DROPDOWN = "dropdown"
    NUMBER = "number"


class LayerType(str, enum.Enum):
    IMAGE = "image"
    TEXT = "text"
    SHAPE = "shape"
    BACKGROUND = "background"


class AssetStatus(str, enum.Enum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"


# ── CustomizationTemplate ────────────────────────────────────────────────────

class CustomizationTemplate(Base, TimestampMixin):
    """Defines the customization blueprint for a product."""
    __tablename__ = "customization_templates"

    __table_args__ = (
        Index("idx_ct_product_id", "product_id"),
    )

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    product_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("products.id", ondelete="CASCADE"), unique=True
    )
    name: Mapped[str] = mapped_column(String(255))
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    # Optional base canvas dimensions for the customization editor (px).
    canvas_width: Mapped[int | None] = mapped_column(Integer, nullable=True)
    canvas_height: Mapped[int | None] = mapped_column(Integer, nullable=True)
    # Freeform config blob for editor-specific settings.
    config: Mapped[dict | None] = mapped_column(JSON, nullable=True)

    # Relationships
    product: Mapped["Product"] = relationship(
        "Product", back_populates="customization_template"
    )
    fields: Mapped[list["CustomizationField"]] = relationship(
        "CustomizationField",
        back_populates="template",
        cascade="all, delete-orphan",
        order_by="CustomizationField.sort_order",
    )
    print_areas: Mapped[list["PrintArea"]] = relationship(
        "PrintArea",
        back_populates="template",
        cascade="all, delete-orphan",
        order_by="PrintArea.sort_order",
    )
    user_customizations: Mapped[list["UserCustomization"]] = relationship(
        "UserCustomization", back_populates="template"
    )


# ── CustomizationField ───────────────────────────────────────────────────────

class CustomizationField(Base, TimestampMixin):
    """A single editable field within a template (text input, image upload, etc.)."""
    __tablename__ = "customization_fields"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    template_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("customization_templates.id", ondelete="CASCADE")
    )
    name: Mapped[str] = mapped_column(String(255))
    field_type: Mapped[FieldType] = mapped_column(Enum(FieldType))
    is_required: Mapped[bool] = mapped_column(Boolean, default=False)
    sort_order: Mapped[int] = mapped_column(Integer, default=0)

    # Constraints / defaults stored as JSON for flexibility.
    # e.g. {"max_length": 50, "min_length": 1, "regex": "^[a-zA-Z ]+$"}
    # or   {"max_file_size_mb": 10, "allowed_types": ["image/png","image/jpeg"]}
    constraints: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    default_value: Mapped[str | None] = mapped_column(String(500), nullable=True)
    placeholder: Mapped[str | None] = mapped_column(String(255), nullable=True)

    # Relationships
    template: Mapped["CustomizationTemplate"] = relationship(
        "CustomizationTemplate", back_populates="fields"
    )
    options: Mapped[list["CustomizationOption"]] = relationship(
        "CustomizationOption",
        back_populates="field",
        cascade="all, delete-orphan",
        order_by="CustomizationOption.sort_order",
    )


# ── CustomizationOption ──────────────────────────────────────────────────────

class CustomizationOption(Base, TimestampMixin):
    """A predefined choice for a field (font name, color hex, dropdown item)."""
    __tablename__ = "customization_options"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    field_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("customization_fields.id", ondelete="CASCADE")
    )
    label: Mapped[str] = mapped_column(String(255))
    value: Mapped[str] = mapped_column(String(500))
    sort_order: Mapped[int] = mapped_column(Integer, default=0)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    # Optional preview (e.g. swatch image URL for a color).
    preview_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    # Extra charge for this option (0 = no surcharge).
    extra_price: Mapped[float] = mapped_column(Numeric(12, 2), default=0)

    # Relationships
    field: Mapped["CustomizationField"] = relationship(
        "CustomizationField", back_populates="options"
    )


# ── PrintArea ────────────────────────────────────────────────────────────────

class PrintArea(Base, TimestampMixin):
    """A spatial region on the product surface where customization is placed."""
    __tablename__ = "print_areas"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    template_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("customization_templates.id", ondelete="CASCADE")
    )
    name: Mapped[str] = mapped_column(String(255))  # e.g. "Front Print", "Back Print"
    # Position & size relative to the product canvas (px or percentage).
    x: Mapped[float] = mapped_column(Numeric(10, 2), default=0)
    y: Mapped[float] = mapped_column(Numeric(10, 2), default=0)
    width: Mapped[float] = mapped_column(Numeric(10, 2))
    height: Mapped[float] = mapped_column(Numeric(10, 2))
    sort_order: Mapped[int] = mapped_column(Integer, default=0)
    # Background image for the area (product mockup crop).
    background_url: Mapped[str | None] = mapped_column(String(500), nullable=True)

    # Relationships
    template: Mapped["CustomizationTemplate"] = relationship(
        "CustomizationTemplate", back_populates="print_areas"
    )
    layers: Mapped[list["DesignLayer"]] = relationship(
        "DesignLayer",
        back_populates="print_area",
        cascade="all, delete-orphan",
        order_by="DesignLayer.z_index",
    )


# ── DesignLayer ──────────────────────────────────────────────────────────────

class DesignLayer(Base, TimestampMixin):
    """A z-ordered layer within a print area (background, text, image overlay)."""
    __tablename__ = "design_layers"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    print_area_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("print_areas.id", ondelete="CASCADE")
    )
    label: Mapped[str] = mapped_column(String(255))
    layer_type: Mapped[LayerType] = mapped_column(Enum(LayerType))
    z_index: Mapped[int] = mapped_column(Integer, default=0)
    is_editable: Mapped[bool] = mapped_column(Boolean, default=True)
    # Default content / configuration for the layer.
    default_config: Mapped[dict | None] = mapped_column(JSON, nullable=True)

    # Relationships
    print_area: Mapped["PrintArea"] = relationship(
        "PrintArea", back_populates="layers"
    )


# ── UserCustomization ────────────────────────────────────────────────────────

class UserCustomization(Base, TimestampMixin):
    """A user's saved customization against a template, before checkout."""
    __tablename__ = "user_customizations"

    __table_args__ = (
        Index("idx_uc_user_id", "user_id"),
        Index("idx_uc_template_id", "template_id"),
    )

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("users.id"))
    template_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("customization_templates.id")
    )
    product_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("products.id"))
    variant_id: Mapped[int | None] = mapped_column(
        BigInteger, ForeignKey("product_variants.id"), nullable=True
    )
    # Structured user input: {field_id: {value, asset_id?, placement?}}
    field_values: Mapped[dict] = mapped_column(JSON)
    preview_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    is_complete: Mapped[bool] = mapped_column(Boolean, default=False)

    # Relationships
    template: Mapped["CustomizationTemplate"] = relationship(
        "CustomizationTemplate", back_populates="user_customizations"
    )
    assets: Mapped[list["CustomizationAsset"]] = relationship(
        "CustomizationAsset", back_populates="user_customization", cascade="all, delete-orphan"
    )


# ── CustomizationAsset ───────────────────────────────────────────────────────

class CustomizationAsset(Base, TimestampMixin):
    """An uploaded file (image, logo) linked to a user customization."""
    __tablename__ = "customization_assets"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    user_customization_id: Mapped[int | None] = mapped_column(
        BigInteger,
        ForeignKey("user_customizations.id", ondelete="SET NULL"),
        nullable=True,
    )
    user_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("users.id"))
    original_filename: Mapped[str] = mapped_column(String(500))
    stored_path: Mapped[str] = mapped_column(String(500))
    file_size: Mapped[int] = mapped_column(BigInteger)
    mime_type: Mapped[str] = mapped_column(String(100))
    thumbnail_path: Mapped[str | None] = mapped_column(String(500), nullable=True)
    status: Mapped[AssetStatus] = mapped_column(
        Enum(AssetStatus), default=AssetStatus.APPROVED
    )

    # Relationships
    user_customization: Mapped[Optional["UserCustomization"]] = relationship(
        "UserCustomization", back_populates="assets"
    )


# ── OrderCustomization ───────────────────────────────────────────────────────

class OrderCustomization(Base, TimestampMixin):
    """Frozen customization snapshot attached to an order item for production."""
    __tablename__ = "order_customizations"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    order_item_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("order_items.id", ondelete="CASCADE"),
        unique=True,
    )
    user_customization_id: Mapped[int | None] = mapped_column(
        BigInteger,
        ForeignKey("user_customizations.id", ondelete="SET NULL"),
        nullable=True,
    )
    # Full snapshot of the template at time of order.
    template_snapshot: Mapped[dict] = mapped_column(JSON)
    # User's field values at time of order.
    field_values: Mapped[dict] = mapped_column(JSON)
    # URLs to uploaded assets (copied/frozen at order time).
    asset_urls: Mapped[list | None] = mapped_column(JSON, nullable=True)
    preview_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    # Production-ready file generated by rendering worker.
    production_file_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    production_status: Mapped[str] = mapped_column(String(50), default="pending")
    production_notes: Mapped[str | None] = mapped_column(Text, nullable=True)

    # Relationships
    order_item: Mapped["OrderItem"] = relationship(
        "OrderItem", back_populates="customization"
    )
