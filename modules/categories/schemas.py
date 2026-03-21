from __future__ import annotations
from pydantic import BaseModel, field_validator
from typing import Optional, List
from slugify import slugify

class CategoryCreate(BaseModel):
    name: str
    parent_id: Optional[int] = None
    description: Optional[str] = None
    image_url: Optional[str] = None
    icon_url: Optional[str] = None
    banner_url: Optional[str] = None
    is_active: bool = True
    is_featured: bool = False
    sort_order: int = 0
    meta_title: Optional[str] = None
    meta_desc: Optional[str] = None

class CategoryUpdate(BaseModel):
    name: Optional[str] = None
    parent_id: Optional[int] = None
    description: Optional[str] = None
    image_url: Optional[str] = None
    icon_url: Optional[str] = None
    banner_url: Optional[str] = None
    is_active: Optional[bool] = None
    is_featured: Optional[bool] = None
    sort_order: Optional[int] = None
    meta_title: Optional[str] = None
    meta_desc: Optional[str] = None

class CategoryOut(BaseModel):
    id: int
    uid: str
    name: str
    slug: str
    parent_id: Optional[int]
    description: Optional[str]
    image_url: Optional[str]
    icon_url: Optional[str]
    banner_url: Optional[str]
    is_active: bool
    is_featured: bool
    sort_order: int
    children: List["CategoryOut"] = []

    model_config = {"from_attributes": True}

class CategoryListOut(BaseModel):
    items: List[CategoryOut]
    total: int
    page: int
    page_size: int
    total_pages: int
    has_next: bool
    has_prev: bool
