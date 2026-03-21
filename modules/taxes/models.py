from sqlalchemy import String, Boolean, BigInteger, Numeric, ForeignKey, Index
from sqlalchemy.orm import Mapped, mapped_column, relationship
from db.base import Base
from db.mixins import TimestampMixin, UidMixin


class TaxZone(Base, UidMixin, TimestampMixin):
    __tablename__ = "tax_zones"

    __table_args__ = (
        Index('idx_tax_zone_name', 'name'),
    )

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(100))
    country: Mapped[str] = mapped_column(String(100))
    state: Mapped[str | None] = mapped_column(String(100))
    postal_code: Mapped[str | None] = mapped_column(String(20))
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)

    rates: Mapped[list["TaxRate"]] = relationship("TaxRate", back_populates="zone", cascade="all, delete-orphan")


class TaxRate(Base, UidMixin, TimestampMixin):
    __tablename__ = "tax_rates"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    zone_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("tax_zones.id"))
    name: Mapped[str] = mapped_column(String(100))
    rate: Mapped[float] = mapped_column(Numeric(5, 2))
    is_compound: Mapped[bool] = mapped_column(Boolean, default=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    priority: Mapped[int] = mapped_column(BigInteger, default=0)

    zone: Mapped["TaxZone"] = relationship("TaxZone", back_populates="rates")
