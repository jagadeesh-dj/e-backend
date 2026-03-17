from sqlalchemy import String, Boolean, BigInteger, Numeric, ForeignKey, Index, Enum
from sqlalchemy.orm import Mapped, mapped_column, relationship
from db.base import Base
from db.mixins import TimestampMixin
from typing import TYPE_CHECKING
import enum

if TYPE_CHECKING:
    from modules.products.models import Product, ProductVariant


class MovementType(str, enum.Enum):
    PURCHASE = "purchase"
    SALE = "sale"
    RETURN = "return"
    ADJUSTMENT = "adjustment"
    RESERVE = "reserve"
    RELEASE = "release"


class Inventory(Base):
    __tablename__ = "inventory"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    product_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("products.id"))
    variant_id: Mapped[int | None] = mapped_column(BigInteger, ForeignKey("product_variants.id"), nullable=True)
    quantity: Mapped[int] = mapped_column(BigInteger, default=0)
    reserved_qty: Mapped[int] = mapped_column(BigInteger, default=0)
    low_stock_alert: Mapped[int] = mapped_column(BigInteger, default=10)

    # Relationships
    product: Mapped["Product"] = relationship("Product", back_populates="inventory")
    variant: Mapped["ProductVariant"] = relationship("ProductVariant")
    movements: Mapped[list["StockMovement"]] = relationship("StockMovement", back_populates="inventory")


class StockMovement(Base, TimestampMixin):
    __tablename__ = "stock_movements"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True)
    inventory_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("inventory.id"))
    type: Mapped[MovementType] = mapped_column(Enum(MovementType))
    quantity: Mapped[int] = mapped_column(BigInteger)
    reference_id: Mapped[int | None] = mapped_column(BigInteger)
    notes: Mapped[str | None] = mapped_column(String(500))

    # Relationships
    inventory: Mapped["Inventory"] = relationship("Inventory", back_populates="movements")