from __future__ import annotations
from pydantic import BaseModel
from typing import Optional, List, Any
from modules.customizations.models import FieldType

class CustomizationFieldCreate(BaseModel):
    label: str
    field_type: FieldType
    placeholder: Optional[str] = None
    is_required: bool = False
    max_length: Optional[int] = None
    options: Optional[List[str]] = None
    sort_order: int = 0

class CustomizationTemplateCreate(BaseModel):
    product_id: int
    name: str
    description: Optional[str] = None
    is_active: bool = True
    max_chars: Optional[int] = None
    preview_image_url: Optional[str] = None
    fields: List[CustomizationFieldCreate] = []

class CustomizationTemplateUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    is_active: Optional[bool] = None
    max_chars: Optional[int] = None
    preview_image_url: Optional[str] = None

class CustomizationFieldOut(BaseModel):
    id: int
    uid: str
    label: str
    field_type: FieldType
    placeholder: Optional[str]
    is_required: bool
    max_length: Optional[int]
    options: Optional[Any]
    sort_order: int
    model_config = {"from_attributes": True}

class CustomizationTemplateOut(BaseModel):
    id: int
    uid: str
    product_id: int
    name: str
    description: Optional[str]
    is_active: bool
    max_chars: Optional[int]
    preview_image_url: Optional[str]
    fields: List[CustomizationFieldOut] = []
    model_config = {"from_attributes": True}
