from __future__ import annotations
import enum
from sqlalchemy import String, Boolean, BigInteger, Text, JSON, ForeignKey, Index, Enum as SAEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship
from db.base import Base
from db.mixins import TimestampMixin, UidMixin
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from modules.products.models import Product
    from modules.orders.models import OrderItem

class FieldType(str, enum.Enum):
    TEXT      = "text"
    TEXTAREA  = "textarea"
    IMAGE     = "image"
    COLOR     = "color"
    SELECT    = "select"
    DATE      = "date"
    NUMBER    = "number"

class CustomizationTemplate(Base, UidMixin, TimestampMixin):
    __tablename__ = "customization_templates"

    __table_args__ = (
        Index("idx_cust_template_product", "product_id"),
    )

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    product_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("products.id"), unique=True, nullable=False)

    name: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[str | None] = mapped_column(Text)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    max_chars: Mapped[int | None] = mapped_column(BigInteger)           # for text fields
    preview_image_url: Mapped[str | None] = mapped_column(String(500))

    product: Mapped["Product"] = relationship("Product", back_populates="customization_template")
    fields: Mapped[list["CustomizationField"]] = relationship(
        "CustomizationField", back_populates="template",
        cascade="all, delete-orphan", order_by="CustomizationField.sort_order"
    )

class CustomizationField(Base, UidMixin, TimestampMixin):
    __tablename__ = "customization_fields"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    template_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("customization_templates.id"), nullable=False)

    label: Mapped[str] = mapped_column(String(200), nullable=False)
    field_type: Mapped[FieldType] = mapped_column(SAEnum(FieldType), nullable=False)
    placeholder: Mapped[str | None] = mapped_column(String(200))
    is_required: Mapped[bool] = mapped_column(Boolean, default=False)
    max_length: Mapped[int | None] = mapped_column(BigInteger)
    options: Mapped[dict | None] = mapped_column(JSON)       # for SELECT type: ["Option A", "Option B"]
    sort_order: Mapped[int] = mapped_column(BigInteger, default=0)

    template: Mapped["CustomizationTemplate"] = relationship("CustomizationTemplate", back_populates="fields")



class CustomizationOrder(Base, UidMixin, TimestampMixin):
    """Stores the user's customization input for a specific order item."""
    __tablename__ = "customization_orders"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    order_item_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("order_items.id"), unique=True, nullable=False)

    # JSON field values submitted by user: {"label": "value", ...}
    field_values: Mapped[dict] = mapped_column(JSON, nullable=False, default=dict)
    preview_image_url: Mapped[str | None] = mapped_column(String(500))
    is_approved: Mapped[bool] = mapped_column(Boolean, default=False)
    admin_note: Mapped[str | None] = mapped_column(Text)

    order_item: Mapped["OrderItem"] = relationship("OrderItem", back_populates="customization")

