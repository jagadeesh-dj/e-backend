"""Pydantic schemas for the customizations module."""

from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional


# ── CustomizationOption ──────────────────────────────────────────────────────

class CustomizationOptionCreate(BaseModel):
    label: str
    value: str
    sort_order: int = 0
    is_active: bool = True
    preview_url: Optional[str] = None
    extra_price: float = 0


class CustomizationOptionOut(CustomizationOptionCreate):
    id: int
    field_id: int

    class Config:
        from_attributes = True


# ── CustomizationField ───────────────────────────────────────────────────────

class CustomizationFieldCreate(BaseModel):
    name: str
    field_type: str  # text, image, color, font_select, dropdown, number
    is_required: bool = False
    sort_order: int = 0
    constraints: Optional[dict] = None
    default_value: Optional[str] = None
    placeholder: Optional[str] = None


class CustomizationFieldUpdate(BaseModel):
    name: Optional[str] = None
    field_type: Optional[str] = None
    is_required: Optional[bool] = None
    sort_order: Optional[int] = None
    constraints: Optional[dict] = None
    default_value: Optional[str] = None
    placeholder: Optional[str] = None


class CustomizationFieldOut(BaseModel):
    id: int
    template_id: int
    name: str
    field_type: str
    is_required: bool
    sort_order: int
    constraints: Optional[dict] = None
    default_value: Optional[str] = None
    placeholder: Optional[str] = None
    options: list[CustomizationOptionOut] = []

    class Config:
        from_attributes = True


# ── DesignLayer ──────────────────────────────────────────────────────────────

class DesignLayerCreate(BaseModel):
    label: str
    layer_type: str  # image, text, shape, background
    z_index: int = 0
    is_editable: bool = True
    default_config: Optional[dict] = None


class DesignLayerOut(BaseModel):
    id: int
    print_area_id: int
    label: str
    layer_type: str
    z_index: int
    is_editable: bool
    default_config: Optional[dict] = None

    class Config:
        from_attributes = True


# ── PrintArea ────────────────────────────────────────────────────────────────

class PrintAreaCreate(BaseModel):
    name: str
    x: float = 0
    y: float = 0
    width: float
    height: float
    sort_order: int = 0
    background_url: Optional[str] = None


class PrintAreaOut(BaseModel):
    id: int
    template_id: int
    name: str
    x: float
    y: float
    width: float
    height: float
    sort_order: int
    background_url: Optional[str] = None
    layers: list[DesignLayerOut] = []

    class Config:
        from_attributes = True


# ── CustomizationTemplate ────────────────────────────────────────────────────

class CustomizationTemplateCreate(BaseModel):
    name: str
    description: Optional[str] = None
    is_active: bool = True
    canvas_width: Optional[int] = None
    canvas_height: Optional[int] = None
    config: Optional[dict] = None


class CustomizationTemplateUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    is_active: Optional[bool] = None
    canvas_width: Optional[int] = None
    canvas_height: Optional[int] = None
    config: Optional[dict] = None


class CustomizationTemplateOut(BaseModel):
    id: int
    product_id: int
    name: str
    description: Optional[str] = None
    is_active: bool
    canvas_width: Optional[int] = None
    canvas_height: Optional[int] = None
    config: Optional[dict] = None
    fields: list[CustomizationFieldOut] = []
    print_areas: list[PrintAreaOut] = []
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class CustomizationTemplateSummaryOut(BaseModel):
    """Lightweight output without nested fields/areas — used in product listings."""
    id: int
    product_id: int
    name: str
    is_active: bool

    class Config:
        from_attributes = True


# ── UserCustomization ────────────────────────────────────────────────────────

class UserCustomizationCreate(BaseModel):
    template_id: int
    product_id: int
    variant_id: Optional[int] = None
    field_values: dict  # {field_id: {value: ..., asset_id?: ..., placement?: ...}}
    preview_url: Optional[str] = None
    is_complete: bool = False


class UserCustomizationOut(BaseModel):
    id: int
    user_id: int
    template_id: int
    product_id: int
    variant_id: Optional[int] = None
    field_values: dict
    preview_url: Optional[str] = None
    is_complete: bool
    assets: list["CustomizationAssetOut"] = []
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# ── CustomizationAsset ───────────────────────────────────────────────────────

class CustomizationAssetOut(BaseModel):
    id: int
    user_customization_id: Optional[int] = None
    user_id: int
    original_filename: str
    stored_path: str
    file_size: int
    mime_type: str
    thumbnail_path: Optional[str] = None
    status: str
    created_at: datetime

    class Config:
        from_attributes = True


# ── OrderCustomization ───────────────────────────────────────────────────────

class OrderCustomizationOut(BaseModel):
    id: int
    order_item_id: int
    user_customization_id: Optional[int] = None
    template_snapshot: dict
    field_values: dict
    asset_urls: Optional[list] = None
    preview_url: Optional[str] = None
    production_file_url: Optional[str] = None
    production_status: str
    production_notes: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True


# ── Cart customized product request ──────────────────────────────────────────

class AddCustomizedProductToCart(BaseModel):
    """Request body to add a customized product to the cart."""
    customization_id: int
    quantity: int = Field(default=1, ge=1)
