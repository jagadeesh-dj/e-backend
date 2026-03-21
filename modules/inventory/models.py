from __future__ import annotations
import enum
from sqlalchemy import String, Boolean, BigInteger, Integer, Text, ForeignKey, Index, Enum as SAEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship
from db.base import Base
from db.mixins import TimestampMixin, UidMixin
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from modules.products.models import Product, ProductVariant

class StockMovementType(str, enum.Enum):
    RESTOCK     = "restock"
    SALE        = "sale"
    RETURN      = "return"
    ADJUSTMENT  = "adjustment"
    RESERVATION = "reservation"
    RELEASE     = "release"

class Inventory(Base, UidMixin, TimestampMixin):
    __tablename__ = "inventory"

    __table_args__ = (
        Index("idx_inventory_product", "product_id"),
        Index("idx_inventory_variant", "variant_id"),
    )

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    product_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("products.id"), nullable=False)
    variant_id: Mapped[int | None] = mapped_column(BigInteger, ForeignKey("product_variants.id"), nullable=True)

    quantity: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    reserved_qty: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    reorder_point: Mapped[int] = mapped_column(Integer, default=5)
    max_stock: Mapped[int | None] = mapped_column(Integer)
    warehouse_location: Mapped[str | None] = mapped_column(String(100))
    track_inventory: Mapped[bool] = mapped_column(Boolean, default=True)

    product: Mapped["Product"] = relationship("Product", back_populates="inventory")
    variant: Mapped["ProductVariant | None"] = relationship("ProductVariant", back_populates="inventory")
    movements: Mapped[list["StockMovement"]] = relationship("StockMovement", back_populates="inventory",
                                                             cascade="all, delete-orphan")

class StockMovement(Base, UidMixin, TimestampMixin):
    __tablename__ = "stock_movements"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    inventory_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("inventory.id"), nullable=False)
    movement_type: Mapped[StockMovementType] = mapped_column(SAEnum(StockMovementType), nullable=False)
    quantity: Mapped[int] = mapped_column(Integer, nullable=False)
    before_qty: Mapped[int] = mapped_column(Integer, nullable=False)
    after_qty: Mapped[int] = mapped_column(Integer, nullable=False)
    reference_id: Mapped[str | None] = mapped_column(String(100))   # order_id, return_id etc.
    note: Mapped[str | None] = mapped_column(Text)

    inventory: Mapped["Inventory"] = relationship("Inventory", back_populates="movements")
