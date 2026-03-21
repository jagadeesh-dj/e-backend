from datetime import datetime
import random
import string
from sqlalchemy import DateTime, func, Boolean, String
from sqlalchemy.orm import Mapped, mapped_column, declared_attr


def generate_short_uid() -> str:
    """
    Generate a 5-character alphanumeric unique ID.
    Uses combination of uppercase letters and digits.
    """
    chars = string.ascii_uppercase + string.digits
    return ''.join(random.choices(chars, k=5))


class UidMixin:
    """Mixin to add a 5-character alphanumeric uid field to models."""
    
    @declared_attr
    def uid(cls) -> Mapped[str]:
        return mapped_column(
            String(5), 
            unique=True, 
            index=True, 
            default=generate_short_uid
        )


class TimestampMixin:
    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=func.now(), onupdate=func.now(), nullable=False
    )


class SoftDeleteMixin:
    deleted_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)

    @property
    def is_deleted(self) -> bool:
        return self.deleted_at is not None