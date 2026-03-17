
from pydantic import BaseModel, EmailStr, field_validator, ConfigDict, computed_field
from pydantic import field_serializer

from datetime import datetime, date
from typing import Optional, Any
import re
import base64
from pathlib import Path


class CategoryBase(BaseModel):
    name: str
    slug: str
    description: Optional[str] = None
    image_url: Optional[str] = None
    is_active: Optional[bool] = True
    sort_order: Optional[int] = 0
    parent_id: Optional[int] = None

    @field_serializer("image_url")
    def encode_avatar(self, value):
        if value and Path(value).exists():
            with open(value, "rb") as f:
                encoded = base64.b64encode(f.read()).decode()
            return f"data:image/png;base64,{encoded}"
        return value


class CategoryCreate(CategoryBase):
    pass


class CategoryUpdate(BaseModel):
    name: Optional[str] = None
    slug: Optional[str] = None
    description: Optional[str] = None
    image_url: Optional[str] = None
    is_active: Optional[bool] = None
    sort_order: Optional[int] = None
    parent_id: Optional[int] = None


class CategoryOut(CategoryBase):
    id: int
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class CategoryTree(CategoryBase):
    id: int
    created_at: Optional[datetime] = None
    children: Optional[list[Any]] = None


class CategoryDropdown(BaseModel):
    id: int
    name: str

    model_config = {
        "from_attributes": True
    }

class CategoryParent(BaseModel):
    id: int
    name: str
    slug: str

    model_config = {
        "from_attributes": True
    }

class CategoryChild(BaseModel):
    id: int
    name: str
    slug: str
    parent_name: str
    parent_slug: str

    model_config = {"from_attributes": True}

    @computed_field
    @property
    def full_name(self) -> str:
        return f"{self.parent_name}/{self.name}"