from pydantic import BaseModel
from datetime import datetime
from typing import Optional, List
from modules.categories.schemas import CategoryOut

from pydantic import BaseModel, EmailStr, field_validator, ConfigDict
from pydantic import field_serializer

from datetime import datetime, date
from typing import Optional
import re
import base64
from pathlib import Path

class ProductImageBase(BaseModel):

    url: Optional[str] = None
    alt_text: Optional[str] = None
    is_primary: Optional[bool] = False
    sort_order: Optional[int] = 0

    @field_serializer("url")
    def encode_image(self, value):
        try:
            file_path = Path(value)

            if file_path.exists():
                with open(file_path, "rb") as f:
                    encoded = base64.b64encode(f.read()).decode()
                return f"data:image/png;base64,{encoded}"

        except Exception as e:
            print("Image encode error:", e)

        return value

class ProductImageCreate(ProductImageBase):
    variant_id: Optional[int] = None
    # If `url` is a data URI (`data:image/...;base64,...`) it will be stored as a file under `uploads/`.


class ProductVariantBase(BaseModel):
    sku: str
    attributes: dict
    price: float
    sale_price: Optional[float] = None
    is_active: Optional[bool] = True


class ProductVariantCreate(ProductVariantBase):
    pass


class ProductBase(BaseModel):
    name: str
    description: Optional[str] = None
    short_desc: Optional[str] = None
    sku: Optional[str] = None
    base_price: float
    sale_price: Optional[float] = None
    cost_price: Optional[float] = None
    currency: Optional[str] = "INR"
    tax_rate: Optional[float] = 18.00
    weight_grams: Optional[int] = None
    brand: Optional[str] = None
    tags: Optional[dict] = None
    meta_title: Optional[str] = None
    meta_desc: Optional[str] = None
    is_active: Optional[bool] = True
    is_featured: Optional[bool] = False
    is_customizable: Optional[bool] = False


class ProductCreate(ProductBase):
    category_id: int
    pass


class ProductUpdate(ProductBase):
    category_id: Optional[int] = None
    pass


class ProductVariantOut(ProductVariantBase):
    id: int
    product_id: int
    stock: Optional[int] = 0
    is_in_stock: Optional[bool] = True

    class Config:
        from_attributes = True


class ProductImageOut(ProductImageBase):
    id: int
    product_id: int
    variant_id: Optional[int] = None

    class Config:
        from_attributes = True


class ProductOut(ProductBase):
    id: int
    uid: str
    category_id: int
    slug: str
    rating_avg: float
    rating_count: int
    created_at: datetime
    updated_at: datetime
    images: List[ProductImageOut] = []
    variants: List[ProductVariantOut] = []
    category: Optional[CategoryOut] = None
    stock: Optional[int] = 0
    is_in_stock: Optional[bool] = True


    class Config:
        from_attributes = True


class ProductListOut(BaseModel):
    items: list[ProductOut]
    total: int
    page: int
    page_size: int
    total_pages: int
    has_next: bool
    has_prev: bool
