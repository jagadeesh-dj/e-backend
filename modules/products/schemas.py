"""Pydantic schemas for the products module.

Production-grade schemas with comprehensive validation for:
- Product: Core product entity with all metadata
- ProductVariant: Variant options (size, color, weight, etc.)
- ProductImage: Product images with base64 support
- ProductAttribute: Product attributes and specifications
- ProductTag: Product tags for categorization
- Brand: Brand information
- ProductDeliveryOption: Delivery options per product
- ProductBundle: Bundle/hamper products
- RelatedProduct: Cross-sell, up-sell, similar products
"""

from __future__ import annotations

from pydantic import (
    BaseModel,
    Field,
    field_validator,
    model_validator,
    ConfigDict,
    HttpUrl,
    computed_field,
)
from datetime import datetime
from typing import Optional, List, Dict, Any, Literal
from enum import Enum
import re
import base64
from pathlib import Path


# ═════════════════════════════════════════════════════════════════════════════
#  ENUMS
# ═════════════════════════════════════════════════════════════════════════════

class ProductType(str, Enum):
    """Product type enumeration."""
    SIMPLE = "simple"
    VARIABLE = "variable"
    CUSTOMIZABLE = "customizable"
    BUNDLE = "bundle"
    DIGITAL = "digital"
    SERVICE = "service"


class RelationType(str, Enum):
    """Product relation type enumeration."""
    CROSS_SELL = "cross_sell"
    UP_SELL = "up_sell"
    SIMILAR = "similar"
    FREQUENTLY_BOUGHT = "frequently_bought"


class AttributeType(str, Enum):
    """Attribute type enumeration."""
    TEXT = "text"
    NUMBER = "number"
    BOOLEAN = "boolean"
    ENUM = "enum"
    COLOR = "color"


class DeliveryType(str, Enum):
    """Delivery type enumeration."""
    STANDARD = "standard"
    SAME_DAY = "same_day"
    MIDNIGHT = "midnight"
    EXPRESS = "express"
    NEXT_DAY = "next_day"


# ═════════════════════════════════════════════════════════════════════════════
#  SHARED VALIDATORS
# ═════════════════════════════════════════════════════════════════════════════

def validate_price(value: float | None) -> float | None:
    """Validate price is non-negative."""
    if value is not None and value < 0:
        raise ValueError("Price cannot be negative")
    return value


def validate_percentage(value: float | None) -> float | None:
    """Validate percentage is between 0 and 100."""
    if value is not None and (value < 0 or value > 100):
        raise ValueError("Percentage must be between 0 and 100")
    return value


def validate_positive_int(value: int | None) -> int | None:
    """Validate integer is positive."""
    if value is not None and value <= 0:
        raise ValueError("Value must be positive")
    return value


def validate_slug(value: str) -> str:
    """Validate slug format."""
    if not re.match(r'^[a-z0-9]+(?:-[a-z0-9]+)*$', value):
        raise ValueError(
            "Slug must contain only lowercase letters, numbers, and hyphens"
        )
    return value


# ═════════════════════════════════════════════════════════════════════════════
#  BRAND SCHEMAS
# ═════════════════════════════════════════════════════════════════════════════

class BrandBase(BaseModel):
    """Base schema for brands."""
    name: str = Field(..., min_length=2, max_length=200, description="Brand name")
    description: Optional[str] = Field(None, max_length=5000, description="Brand description")
    website: Optional[str] = Field(None, max_length=255, description="Brand website URL")
    logo_url: Optional[str] = Field(None, max_length=500, description="Brand logo URL")
    banner_url: Optional[str] = Field(None, max_length=500, description="Brand banner URL")
    is_active: bool = Field(default=True, description="Whether brand is active")
    sort_order: int = Field(default=0, ge=0, description="Display order")


class BrandCreate(BrandBase):
    """Schema for creating a brand."""
    slug: str = Field(..., min_length=2, max_length=200, description="URL-friendly slug")

    @field_validator('slug')
    @classmethod
    def validate_slug_format(cls, v: str) -> str:
        return validate_slug(v)


class BrandUpdate(BaseModel):
    """Schema for updating a brand."""
    name: Optional[str] = Field(None, min_length=2, max_length=200)
    slug: Optional[str] = Field(None, min_length=2, max_length=200)
    description: Optional[str] = Field(None, max_length=5000)
    website: Optional[str] = Field(None, max_length=255)
    logo_url: Optional[str] = Field(None, max_length=500)
    banner_url: Optional[str] = Field(None, max_length=500)
    is_active: Optional[bool] = None
    sort_order: Optional[int] = Field(None, ge=0)

    @field_validator('slug')
    @classmethod
    def validate_slug_format(cls, v: str | None) -> str | None:
        if v is not None:
            return validate_slug(v)
        return v


class BrandOut(BrandBase):
    """Schema for brand output."""
    id: int
    uid: str
    slug: str
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


# ═════════════════════════════════════════════════════════════════════════════
#  PRODUCT IMAGE SCHEMAS
# ═════════════════════════════════════════════════════════════════════════════

class ProductImageBase(BaseModel):
    """Base schema for product images."""
    url: str = Field(..., max_length=2000, description="Image URL or base64 data URI")
    alt_text: Optional[str] = Field(None, max_length=255, description="Alt text for accessibility")
    is_primary: bool = Field(default=False, description="Whether this is the primary image")
    sort_order: int = Field(default=0, ge=0, description="Display order")

    @field_validator('url')
    @classmethod
    def validate_image_url(cls, v: str) -> str:
        """Validate image URL or base64 data URI."""
        if v.startswith('data:'):
            # Validate base64 data URI format
            if not re.match(r'^data:image/(jpeg|jpg|png|webp|gif);base64,', v):
                raise ValueError(
                    "Invalid image data URI. Must be format: data:image/[type];base64,..."
                )
        elif not v.startswith(('http://', 'https://', '/')):
            raise ValueError("URL must be a valid HTTP(S) URL or path")
        return v


class ProductImageCreate(ProductImageBase):
    """Schema for creating a product image."""
    variant_id: Optional[int] = Field(None, gt=0, description="Associated variant ID")


class ProductImageUpdate(BaseModel):
    """Schema for updating a product image."""
    url: Optional[str] = Field(None, max_length=2000)
    alt_text: Optional[str] = Field(None, max_length=255)
    is_primary: Optional[bool] = None
    sort_order: Optional[int] = Field(None, ge=0)

    @field_validator('url')
    @classmethod
    def validate_image_url(cls, v: str | None) -> str | None:
        if v is not None:
            if v.startswith('data:'):
                if not re.match(r'^data:image/(jpeg|jpg|png|webp|gif);base64,', v):
                    raise ValueError("Invalid image data URI format")
            elif not v.startswith(('http://', 'https://', '/')):
                raise ValueError("URL must be a valid HTTP(S) URL or path")
        return v


class ProductImageOut(ProductImageBase):
    """Schema for product image output."""
    id: int
    uid: str
    product_id: int
    variant_id: Optional[int] = None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


# ═════════════════════════════════════════════════════════════════════════════
#  PRODUCT VARIANT SCHEMAS
# ═════════════════════════════════════════════════════════════════════════════

class ProductVariantBase(BaseModel):
    """Base schema for product variants."""
    sku: str = Field(..., min_length=1, max_length=100, description="Stock keeping unit")
    name: Optional[str] = Field(None, max_length=200, description="Variant name (e.g., '1kg Chocolate')")
    attributes: Dict[str, Any] = Field(..., description="Variant attributes (e.g., {'size': 'L', 'color': 'Red'})")
    price: float = Field(..., gt=0, description="Variant price")
    sale_price: Optional[float] = Field(None, gt=0, description="Sale price (if on sale)")
    weight_grams: Optional[int] = Field(None, gt=0, description="Weight in grams")
    is_active: bool = Field(default=True, description="Whether variant is active")
    is_default: bool = Field(default=False, description="Whether this is the default variant")
    sort_order: int = Field(default=0, ge=0, description="Display order")

    @model_validator(mode='after')
    def validate_prices(self) -> ProductVariantBase:
        """Validate sale price is less than regular price."""
        if self.sale_price is not None and self.price is not None:
            if self.sale_price >= self.price:
                raise ValueError("Sale price must be less than regular price")
        return self


class ProductVariantCreate(ProductVariantBase):
    """Schema for creating a product variant."""
    pass


class ProductVariantUpdate(BaseModel):
    """Schema for updating a product variant."""
    sku: Optional[str] = Field(None, min_length=1, max_length=100)
    name: Optional[str] = Field(None, max_length=200)
    attributes: Optional[Dict[str, Any]] = None
    price: Optional[float] = Field(None, gt=0)
    sale_price: Optional[float] = Field(None, gt=0)
    weight_grams: Optional[int] = Field(None, gt=0)
    is_active: Optional[bool] = None
    is_default: Optional[bool] = None
    sort_order: Optional[int] = Field(None, ge=0)

    @model_validator(mode='after')
    def validate_prices(self) -> ProductVariantUpdate:
        """Validate sale price is less than regular price."""
        if self.sale_price is not None and self.price is not None:
            if self.sale_price >= self.price:
                raise ValueError("Sale price must be less than regular price")
        return self


class ProductVariantOut(ProductVariantBase):
    """Schema for product variant output."""
    id: int
    uid: str
    product_id: int
    stock: Optional[int] = Field(default=0, ge=0, description="Available stock")
    is_in_stock: bool = Field(default=False, description="Whether variant is in stock")
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


# ═════════════════════════════════════════════════════════════════════════════
#  PRODUCT ATTRIBUTE SCHEMAS
# ═════════════════════════════════════════════════════════════════════════════

class ProductAttributeValueBase(BaseModel):
    """Base schema for attribute values."""
    value: str = Field(..., min_length=1, max_length=100, description="Attribute value")
    slug: str = Field(..., min_length=1, max_length=100, description="URL-friendly slug")
    sort_order: int = Field(default=0, ge=0, description="Display order")
    is_active: bool = Field(default=True, description="Whether value is active")

    @field_validator('slug')
    @classmethod
    def validate_slug_format(cls, v: str) -> str:
        return validate_slug(v)


class ProductAttributeValueCreate(ProductAttributeValueBase):
    """Schema for creating an attribute value."""
    pass


class ProductAttributeValueOut(ProductAttributeValueBase):
    """Schema for attribute value output."""
    id: int
    uid: str
    attribute_id: int
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class ProductAttributeBase(BaseModel):
    """Base schema for product attributes."""
    name: str = Field(..., min_length=2, max_length=100, description="Attribute name")
    code: str = Field(..., min_length=2, max_length=50, description="Attribute code (e.g., 'color', 'size')")
    type: AttributeType = Field(..., description="Attribute type")
    unit: Optional[str] = Field(None, max_length=30, description="Unit of measurement (e.g., 'kg', 'cm')")
    is_filterable: bool = Field(default=False, description="Whether attribute is filterable in listings")
    is_required: bool = Field(default=False, description="Whether attribute is required for products")
    sort_order: int = Field(default=0, ge=0, description="Display order")
    is_active: bool = Field(default=True, description="Whether attribute is active")

    @field_validator('code')
    @classmethod
    def validate_code_format(cls, v: str) -> str:
        """Validate attribute code is snake_case."""
        if not re.match(r'^[a-z][a-z0-9_]*$', v):
            raise ValueError("Code must be snake_case (e.g., 'flower_color')")
        return v


class ProductAttributeCreate(ProductAttributeBase):
    """Schema for creating a product attribute."""
    values: Optional[List[ProductAttributeValueCreate]] = Field(
        None, min_length=1, description="Initial attribute values"
    )


class ProductAttributeUpdate(BaseModel):
    """Schema for updating a product attribute."""
    name: Optional[str] = Field(None, min_length=2, max_length=100)
    code: Optional[str] = Field(None, min_length=2, max_length=50)
    type: Optional[AttributeType] = None
    unit: Optional[str] = Field(None, max_length=30)
    is_filterable: Optional[bool] = None
    is_required: Optional[bool] = None
    sort_order: Optional[int] = Field(None, ge=0)
    is_active: Optional[bool] = None

    @field_validator('code')
    @classmethod
    def validate_code_format(cls, v: str | None) -> str | None:
        if v is not None:
            if not re.match(r'^[a-z][a-z0-9_]*$', v):
                raise ValueError("Code must be snake_case")
        return v


class ProductAttributeOut(ProductAttributeBase):
    """Schema for product attribute output."""
    id: int
    uid: str
    values: List[ProductAttributeValueOut] = []
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class ProductAttributeAssignmentBase(BaseModel):
    """Base schema for product attribute assignments."""
    attribute_id: int = Field(..., gt=0, description="Attribute ID")
    value_id: Optional[int] = Field(None, gt=0, description="Attribute value ID (for enum types)")
    raw_value: Optional[str] = Field(None, max_length=200, description="Raw value (for text/number types)")


class ProductAttributeAssignmentCreate(ProductAttributeAssignmentBase):
    """Schema for creating a product attribute assignment."""
    pass


class ProductAttributeAssignmentOut(BaseModel):
    """Schema for product attribute assignment output."""
    id: int
    uid: str
    product_id: int
    attribute_id: int
    attribute_name: str
    attribute_code: str
    value_id: Optional[int] = None
    value: Optional[str] = None
    raw_value: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)


# ═════════════════════════════════════════════════════════════════════════════
#  PRODUCT TAG SCHEMAS
# ═════════════════════════════════════════════════════════════════════════════

class ProductTagBase(BaseModel):
    """Base schema for product tags."""
    name: str = Field(..., min_length=2, max_length=100, description="Tag name")
    slug: str = Field(..., min_length=2, max_length=100, description="URL-friendly slug")
    is_active: bool = Field(default=True, description="Whether tag is active")

    @field_validator('slug')
    @classmethod
    def validate_slug_format(cls, v: str) -> str:
        return validate_slug(v)


class ProductTagCreate(ProductTagBase):
    """Schema for creating a product tag."""
    pass


class ProductTagUpdate(BaseModel):
    """Schema for updating a product tag."""
    name: Optional[str] = Field(None, min_length=2, max_length=100)
    slug: Optional[str] = Field(None, min_length=2, max_length=100)
    is_active: Optional[bool] = None

    @field_validator('slug')
    @classmethod
    def validate_slug_format(cls, v: str | None) -> str | None:
        if v is not None:
            return validate_slug(v)
        return v


class ProductTagOut(ProductTagBase):
    """Schema for product tag output."""
    id: int
    uid: str
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class ProductTagAssignmentCreate(BaseModel):
    """Schema for assigning a tag to a product."""
    tag_id: int = Field(..., gt=0, description="Tag ID")


class ProductTagAssignmentOut(BaseModel):
    """Schema for product tag assignment output."""
    id: int
    uid: str
    product_id: int
    tag_id: int
    tag_name: str
    tag_slug: str

    model_config = ConfigDict(from_attributes=True)


# ═════════════════════════════════════════════════════════════════════════════
#  PRODUCT DELIVERY OPTION SCHEMAS
# ═════════════════════════════════════════════════════════════════════════════

class ProductDeliveryOptionBase(BaseModel):
    """Base schema for product delivery options."""
    delivery_type: DeliveryType = Field(..., description="Delivery type")
    extra_charge: float = Field(default=0.0, ge=0, description="Extra charge for this delivery")
    cutoff_time: Optional[str] = Field(None, pattern=r'^\d{2}:\d{2}$', description="Order cutoff time (HH:MM)")
    is_available: bool = Field(default=True, description="Whether delivery is available")


class ProductDeliveryOptionCreate(ProductDeliveryOptionBase):
    """Schema for creating a product delivery option."""
    pass


class ProductDeliveryOptionUpdate(BaseModel):
    """Schema for updating a product delivery option."""
    delivery_type: Optional[DeliveryType] = None
    extra_charge: Optional[float] = Field(None, ge=0)
    cutoff_time: Optional[str] = Field(None, pattern=r'^\d{2}:\d{2}$')
    is_available: Optional[bool] = None


class ProductDeliveryOptionOut(ProductDeliveryOptionBase):
    """Schema for product delivery option output."""
    id: int
    uid: str
    product_id: int
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


# ═════════════════════════════════════════════════════════════════════════════
#  PRODUCT BUNDLE SCHEMAS
# ═════════════════════════════════════════════════════════════════════════════

class ProductBundleItemBase(BaseModel):
    """Base schema for bundle items."""
    item_id: int = Field(..., gt=0, description="Product ID of the bundle item")
    quantity: int = Field(default=1, gt=0, description="Quantity of this item in bundle")
    override_price: Optional[float] = Field(None, ge=0, description="Override price inside bundle")


class ProductBundleItemCreate(ProductBundleItemBase):
    """Schema for creating a bundle item."""
    pass


class ProductBundleItemOut(BaseModel):
    """Schema for bundle item output."""
    id: int
    uid: str
    bundle_id: int
    item_id: int
    item_name: str
    item_slug: str
    item_price: float
    quantity: int
    override_price: Optional[float] = None
    effective_price: float  # override_price or item_price

    model_config = ConfigDict(from_attributes=True)


# ═════════════════════════════════════════════════════════════════════════════
#  RELATED PRODUCT SCHEMAS
# ═════════════════════════════════════════════════════════════════════════════

class RelatedProductBase(BaseModel):
    """Base schema for related products."""
    related_product_id: int = Field(..., gt=0, description="Related product ID")
    relation_type: RelationType = Field(..., description="Type of relation")


class RelatedProductCreate(RelatedProductBase):
    """Schema for creating a related product."""
    pass


class RelatedProductOut(BaseModel):
    """Schema for related product output."""
    id: int
    uid: str
    product_id: int
    related_product_id: int
    related_product_name: str
    related_product_slug: str
    related_product_price: float
    related_product_image: Optional[str] = None
    relation_type: RelationType

    model_config = ConfigDict(from_attributes=True)


# ═════════════════════════════════════════════════════════════════════════════
#  PRODUCT SCHEMAS
# ═════════════════════════════════════════════════════════════════════════════

class ProductBase(BaseModel):
    """Base schema for products."""
    # Core info
    name: str = Field(..., min_length=3, max_length=500, description="Product name")
    description: Optional[str] = Field(None, max_length=10000, description="Full product description")
    short_desc: Optional[str] = Field(None, max_length=500, description="Short description")

    # Pricing
    base_price: float = Field(..., gt=0, description="Base price")
    sale_price: Optional[float] = Field(None, gt=0, description="Sale price")
    cost_price: Optional[float] = Field(None, ge=0, description="Cost price (for profit calculation)")
    currency: str = Field(default="INR", max_length=3, description="Currency code")
    tax_rate: float = Field(default=18.00, ge=0, le=100, description="Tax rate percentage")

    # Physical properties
    weight_grams: Optional[int] = Field(None, gt=0, description="Weight in grams")
    length_mm: Optional[int] = Field(None, gt=0, description="Length in mm")
    width_mm: Optional[int] = Field(None, gt=0, description="Width in mm")
    height_mm: Optional[int] = Field(None, gt=0, description="Height in mm")

    # Perishable flags
    is_perishable: bool = Field(default=False, description="Whether product is perishable")
    shelf_life_days: Optional[int] = Field(None, gt=0, description="Shelf life in days")

    # Metadata
    occasions: Optional[List[str]] = Field(None, description="Occasions (e.g., ['birthday', 'anniversary'])")
    recipient_types: Optional[List[str]] = Field(None, description="Recipient types (e.g., ['him', 'her'])")
    age_groups: Optional[List[str]] = Field(None, description="Age groups (e.g., ['18-25', '26-35'])")

    # Flags
    is_active: bool = Field(default=True, description="Whether product is active")
    is_featured: bool = Field(default=False, description="Whether product is featured")
    is_customizable: bool = Field(default=False, description="Whether product supports customization")

    # SEO
    meta_title: Optional[str] = Field(None, max_length=255, description="SEO meta title")
    meta_desc: Optional[str] = Field(None, max_length=500, description="SEO meta description")

    @model_validator(mode='after')
    def validate_prices(self) -> ProductBase:
        """Validate sale price is less than base price."""
        if self.sale_price is not None and self.base_price is not None:
            if self.sale_price >= self.base_price:
                raise ValueError("Sale price must be less than base price")
        return self

    @model_validator(mode='after')
    def validate_perishable(self) -> ProductBase:
        """Validate shelf life is set for perishable products."""
        if self.is_perishable and self.shelf_life_days is None:
            raise ValueError("Shelf life days is required for perishable products")
        return self


class ProductCreate(ProductBase):
    """Schema for creating a product."""
    category_id: int = Field(..., gt=0, description="Category ID")
    brand_id: Optional[int] = Field(None, gt=0, description="Brand ID")
    product_type: ProductType = Field(default=ProductType.SIMPLE, description="Product type")
    sku: Optional[str] = Field(None, max_length=100, description="Stock keeping unit")

    # Initial images
    images: Optional[List[ProductImageCreate]] = Field(
        None, min_length=1, description="Initial product images"
    )

    # Initial variants (for VARIABLE type)
    variants: Optional[List[ProductVariantCreate]] = Field(
        None, min_length=1, description="Initial variants (for variable products)"
    )

    # Initial attributes
    attribute_assignments: Optional[List[ProductAttributeAssignmentCreate]] = Field(
        None, description="Product attributes"
    )

    # Initial tags
    tag_assignments: Optional[List[ProductTagAssignmentCreate]] = Field(
        None, description="Product tags"
    )

    # Initial delivery options
    delivery_options: Optional[List[ProductDeliveryOptionCreate]] = Field(
        None, description="Delivery options"
    )

    # Initial bundle items (for BUNDLE type)
    bundle_items: Optional[List[ProductBundleItemCreate]] = Field(
        None, min_length=2, description="Bundle items (for bundle products)"
    )

    @model_validator(mode='after')
    def validate_product_type(self) -> ProductCreate:
        """Validate product type specific requirements."""
        if self.product_type == ProductType.VARIABLE and not self.variants:
            raise ValueError("Variable products must have at least one variant")
        if self.product_type == ProductType.BUNDLE and not self.bundle_items:
            raise ValueError("Bundle products must have at least two bundle items")
        return self


class ProductUpdate(BaseModel):
    """Schema for updating a product."""
    # Core info
    name: Optional[str] = Field(None, min_length=3, max_length=500)
    description: Optional[str] = Field(None, max_length=10000)
    short_desc: Optional[str] = Field(None, max_length=500)

    # Pricing
    base_price: Optional[float] = Field(None, gt=0)
    sale_price: Optional[float] = Field(None, gt=0)
    cost_price: Optional[float] = Field(None, ge=0)
    currency: Optional[str] = Field(None, max_length=3)
    tax_rate: Optional[float] = Field(None, ge=0, le=100)

    # Physical properties
    weight_grams: Optional[int] = Field(None, gt=0)
    length_mm: Optional[int] = Field(None, gt=0)
    width_mm: Optional[int] = Field(None, gt=0)
    height_mm: Optional[int] = Field(None, gt=0)

    # Perishable flags
    is_perishable: Optional[bool] = None
    shelf_life_days: Optional[int] = Field(None, gt=0)

    # Metadata
    occasions: Optional[List[str]] = None
    recipient_types: Optional[List[str]] = None
    age_groups: Optional[List[str]] = None

    # Flags
    is_active: Optional[bool] = None
    is_featured: Optional[bool] = None
    is_customizable: Optional[bool] = None

    # SEO
    meta_title: Optional[str] = Field(None, max_length=255)
    meta_desc: Optional[str] = Field(None, max_length=500)

    # Category and brand
    category_id: Optional[int] = Field(None, gt=0)
    brand_id: Optional[int] = Field(None, gt=0)

    # Product type (cannot be changed after creation)
    # product_type: Optional[ProductType] = None  # Typically not updatable

    @model_validator(mode='after')
    def validate_prices(self) -> ProductUpdate:
        """Validate sale price is less than base price."""
        if self.sale_price is not None and self.base_price is not None:
            if self.sale_price >= self.base_price:
                raise ValueError("Sale price must be less than base price")
        return self


class ProductOut(ProductBase):
    """Schema for product output."""
    id: int
    uid: str
    slug: str
    category_id: int
    brand_id: Optional[int] = None
    product_type: ProductType
    sku: Optional[str] = None

    # Ratings
    rating_avg: float = Field(default=0.00, ge=0, le=5, description="Average rating")
    rating_count: int = Field(default=0, ge=0, description="Number of ratings")

    # Stock (computed)
    stock: Optional[int] = Field(default=0, ge=0, description="Available stock")
    is_in_stock: bool = Field(default=False, description="Whether product is in stock")

    # Relationships
    images: List[ProductImageOut] = []
    variants: List[ProductVariantOut] = []
    category: Optional[dict] = None  # CategoryOut would cause circular import
    brand: Optional[BrandOut] = None
    attributes: List[ProductAttributeAssignmentOut] = []
    tags: List[ProductTagAssignmentOut] = []
    delivery_options: List[ProductDeliveryOptionOut] = []
    bundle_items: List[ProductBundleItemOut] = []
    related_products: List[RelatedProductOut] = []

    # Timestamps
    created_at: datetime
    updated_at: datetime
    deleted_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)


class ProductSummaryOut(BaseModel):
    """Lightweight product summary for listings."""
    id: int
    uid: str
    slug: str
    name: str
    short_desc: Optional[str] = None
    base_price: float
    sale_price: Optional[float] = None
    currency: str
    is_active: bool
    is_featured: bool
    is_in_stock: bool
    stock: Optional[int] = None
    rating_avg: float
    rating_count: int
    primary_image_url: Optional[str] = None
    product_type: ProductType
    is_customizable: bool
    category_id: int
    category_name: Optional[str] = None
    brand_id: Optional[int] = None
    brand_name: Optional[str] = None


class ProductListOut(BaseModel):
    """Paginated list of products."""
    items: List[ProductSummaryOut]
    total: int
    page: int
    page_size: int
    total_pages: int
    has_next: bool
    has_prev: bool


# ═════════════════════════════════════════════════════════════════════════════
#  BULK UPLOAD SCHEMAS
# ═════════════════════════════════════════════════════════════════════════════

class ProductBulkUploadResponse(BaseModel):
    """Response for product bulk upload."""
    inserted: int
    skipped: int
    failed: int
    skipped_rows: List[dict] = []
    errors: List[dict] = []


# ═════════════════════════════════════════════════════════════════════════════
#  FILTER & SORT OPTIONS
# ═════════════════════════════════════════════════════════════════════════════

class ProductFilterOptions(BaseModel):
    """Filter options for product listing."""
    category_id: Optional[int] = Field(None, gt=0, description="Filter by category")
    brand_id: Optional[int] = Field(None, gt=0, description="Filter by brand")
    product_type: Optional[ProductType] = Field(None, description="Filter by product type")
    min_price: Optional[float] = Field(None, ge=0, description="Minimum price")
    max_price: Optional[float] = Field(None, ge=0, description="Maximum price")
    is_featured: Optional[bool] = Field(None, description="Filter featured products")
    is_customizable: Optional[bool] = Field(None, description="Filter customizable products")
    is_in_stock: Optional[bool] = Field(None, description="Filter in-stock products")
    occasions: Optional[List[str]] = Field(None, description="Filter by occasions")
    recipient_types: Optional[List[str]] = Field(None, description="Filter by recipient types")
    age_groups: Optional[List[str]] = Field(None, description="Filter by age groups")
    attribute_filters: Optional[Dict[str, List[str]]] = Field(
        None, description="Attribute filters (e.g., {'color': ['red', 'blue']})"
    )
    tags: Optional[List[str]] = Field(None, description="Filter by tag slugs")


class ProductSortOptions(BaseModel):
    """Sort options for product listing."""
    sort_by: str = Field(
        default="created_at",
        enum=[
            "created_at", "updated_at", "name", "base_price",
            "sale_price", "rating_avg", "rating_count", "stock"
        ],
        description="Field to sort by"
    )
    sort_order: str = Field(default="desc", enum=["asc", "desc"], description="Sort order")
