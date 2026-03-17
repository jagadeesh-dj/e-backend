from __future__ import annotations

from fastapi import APIRouter, Depends, Query, File, UploadFile, Request, Header
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.exc import IntegrityError
from db.session import get_db
from modules.products.service import ProductService
from modules.products.schemas import (
    ProductCreate,
    ProductImageCreate,
    ProductVariantCreate,
)
from modules.categories.repository import CategoryRepository
from modules.inventory.service import InventoryService
from utils.pagination import PaginationParams
from dependencies import get_current_admin
from core.responses import ApiResponse, success_response, paginated_response, created_response, deleted_response
from core.config import settings
from slugify import slugify
import csv
import io
import json
import math
from pathlib import Path
import pandas as pd

router = APIRouter(prefix="/products", tags=["Products"])


@router.get("/")
async def list_products(
    pagination: PaginationParams = Depends(),
    category_id: int | None = Query(None),
    search: str | None = Query(None, max_length=100),
    min_price: float | None = Query(None, ge=0),
    max_price: float | None = Query(None, ge=0),
    sort_by: str = Query("created_at", enum=["created_at", "base_price", "rating_avg"]),
    sort_order: str = Query("desc", enum=["asc", "desc"]),
    include_inactive: bool = Query(False, description="Set true to include inactive products"),
    db: AsyncSession = Depends(get_db),
):
    result = await ProductService(db).list_products(
        pagination,
        category_id,
        search,
        min_price,
        max_price,
        sort_by,
        sort_order,
        include_inactive=include_inactive,
    )
    return paginated_response(
        items=result.items,
        page=result.page,
        page_size=result.page_size,
        total=result.total,
        message="Products retrieved successfully"
    )


@router.get("/{product_id:int}")
async def get_product_by_id(product_id: int, db: AsyncSession = Depends(get_db)):
    product = await ProductService(db).get_by_id(product_id)
    return success_response(
        data=product.model_dump() if hasattr(product, 'model_dump') else dict(product),
        message="Product retrieved successfully"
    )


@router.get("/{slug}")
async def get_product(slug: str, db: AsyncSession = Depends(get_db)):
    product = await ProductService(db).get_by_slug(slug)
    return success_response(
        data=product.model_dump() if hasattr(product, 'model_dump') else dict(product),
        message="Product retrieved successfully"
    )


@router.post("/", status_code=201, dependencies=[Depends(get_current_admin)])
async def create_product(payload: ProductCreate, db: AsyncSession = Depends(get_db)):
    product = await ProductService(db).create_product(payload)
    return created_response(
        data=product.model_dump() if hasattr(product, 'model_dump') else dict(product),
        message="Product created successfully"
    )


@router.put("/{product_id}", dependencies=[Depends(get_current_admin)])
async def update_product(
    product_id: int, payload: ProductCreate, db: AsyncSession = Depends(get_db)
):
    product = await ProductService(db).update_product(product_id, payload)
    return success_response(
        data=product.model_dump(mode="json"),
        message="Product updated successfully"
    )


@router.delete("/{product_id}", status_code=204, dependencies=[Depends(get_current_admin)])
async def delete_product(product_id: int, db: AsyncSession = Depends(get_db)):
    await ProductService(db).soft_delete(product_id)
    return deleted_response(message="Product deleted successfully")


@router.post("/{product_id}/images", status_code=201, dependencies=[Depends(get_current_admin)])
async def add_product_image(
    product_id: int,
    payload: ProductImageCreate,
    db: AsyncSession = Depends(get_db),
):
    image = await ProductService(db).add_image(product_id, payload)
    return created_response(
        data=image.model_dump() if hasattr(image, 'model_dump') else dict(image),
        message="Product image added successfully"
    )


@router.delete("/images/{image_id}", status_code=204, dependencies=[Depends(get_current_admin)])
async def delete_product_image(image_id: int, db: AsyncSession = Depends(get_db)):
    await ProductService(db).delete_image(image_id)
    return deleted_response(message="Product image deleted successfully")


@router.post("/{product_id}/variants", status_code=201, dependencies=[Depends(get_current_admin)])
async def add_product_variant(
    product_id: int,
    payload: ProductVariantCreate,
    db: AsyncSession = Depends(get_db),
):
    variant = await ProductService(db).add_variant(product_id, payload)
    return created_response(
        data=variant.model_dump() if hasattr(variant, 'model_dump') else dict(variant),
        message="Product variant added successfully"
    )


@router.delete("/variants/{variant_id}", status_code=204, dependencies=[Depends(get_current_admin)])
async def delete_product_variant(variant_id: int, db: AsyncSession = Depends(get_db)):
    await ProductService(db).delete_variant(variant_id)
    return deleted_response(message="Product variant deleted successfully")


_KEY_ALIASES: dict[str, str] = {
    "category": "category_slug",
    "categoryid": "category_id",
    "category_slug": "category_slug",
    "categoryslug": "category_slug",
    "category_name": "category_name",
    "categoryname": "category_name",
    "shortdesc": "short_desc",
    "baseprice": "base_price",
    "price": "base_price",
    "saleprice": "sale_price",
    "costprice": "cost_price",
    "taxrate": "tax_rate",
    "weight": "weight_grams",
    "weightgrams": "weight_grams",
    "active": "is_active",
    "featured": "is_featured",
    "image": "image_url",
    "imageurl": "image_url",
}


def _normalize_key(key: object) -> str:
    raw = str(key).strip().lower().replace(" ", "_")
    raw = raw.replace("-", "_")
    return _KEY_ALIASES.get(raw, raw)


def _is_blank(value: object) -> bool:
    if value is None:
        return True
    try:
        if pd.isna(value):
            return True
    except Exception:
        pass
    if isinstance(value, str) and value.strip() == "":
        return True
    if isinstance(value, str) and value.strip().lower() in {"none", "null", "nan"}:
        return True
    return False


def _parse_optional_int(value: object, *, field_name: str) -> int | None:
    if _is_blank(value):
        return None
    if isinstance(value, bool):
        raise ValueError(f"{field_name} must be an integer")
    if isinstance(value, int):
        return value
    if isinstance(value, float):
        if math.isnan(value):
            return None
        if not value.is_integer():
            raise ValueError(f"{field_name} must be an integer")
        return int(value)

    text = str(value).strip()
    try:
        parsed_float = float(text)
    except ValueError as e:
        raise ValueError(f"{field_name} must be an integer") from e

    if not parsed_float.is_integer():
        raise ValueError(f"{field_name} must be an integer")
    return int(parsed_float)


def _parse_optional_float(value: object, *, field_name: str) -> float | None:
    if _is_blank(value):
        return None
    if isinstance(value, bool):
        raise ValueError(f"{field_name} must be a number")
    if isinstance(value, (int, float)):
        parsed = float(value)
        if math.isnan(parsed):
            return None
        return parsed

    text = str(value).strip()
    try:
        return float(text)
    except ValueError as e:
        raise ValueError(f"{field_name} must be a number") from e


def _parse_required_float(value: object, *, field_name: str) -> float:
    parsed = _parse_optional_float(value, field_name=field_name)
    if parsed is None:
        raise ValueError(f"Missing required field: {field_name}")
    return parsed


def _parse_optional_bool(value: object, *, field_name: str, default: bool = True) -> bool:
    if _is_blank(value):
        return default
    if isinstance(value, bool):
        return value
    if isinstance(value, int):
        return value != 0
    if isinstance(value, float):
        if math.isnan(value):
            return default
        return int(value) != 0

    text = str(value).strip().lower()
    if text in {"true", "t", "yes", "y", "1", "active"}:
        return True
    if text in {"false", "f", "no", "n", "0", "inactive"}:
        return False

    raise ValueError(f"{field_name} must be a boolean")


def _parse_optional_str(value: object) -> str | None:
    if _is_blank(value):
        return None
    return str(value).strip()


def _parse_optional_json_dict(value: object, *, field_name: str) -> dict | None:
    if _is_blank(value):
        return None
    if isinstance(value, dict):
        return value
    if isinstance(value, str):
        text = value.strip()
        if not text:
            return None
        try:
            parsed = json.loads(text)
        except json.JSONDecodeError as e:
            raise ValueError(f"{field_name} must be valid JSON") from e
        if not isinstance(parsed, dict):
            raise ValueError(f"{field_name} must be a JSON object")
        return parsed
    raise ValueError(f"{field_name} must be a JSON object")


def _detect_file_extension(filename: str | None) -> str | None:
    if not filename:
        return None
    return Path(filename).suffix.lower() or None


def _parse_csv_bytes(contents: bytes) -> list[dict]:
    text = contents.decode("utf-8-sig")
    reader = csv.DictReader(io.StringIO(text))
    return list(reader)


def _parse_excel_bytes(contents: bytes) -> list[dict]:
    df = pd.read_excel(io.BytesIO(contents))
    df.columns = [_normalize_key(c) for c in df.columns]
    return df.to_dict(orient="records")


@router.post("/product-bulk-upload", response_model=ApiResponse)
async def bulk_upload_products(
    request: Request,
    file: UploadFile | None = File(default=None),
    filename: str | None = Query(
        default=None,
        description="Required when sending raw binary body (no multipart). Example: products.xlsx",
    ),
    x_filename: str | None = Header(default=None, alias="X-Filename"),
    current_user=Depends(get_current_admin),
    db: AsyncSession = Depends(get_db),
):
    service = ProductService(db)
    category_repo = CategoryRepository(db)
    inventory_service = InventoryService(db)

    try:
        if file is not None:
            contents = await file.read()
            effective_filename = file.filename
        else:
            contents = await request.body()
            effective_filename = filename or x_filename

        if not contents:
            return ApiResponse(success=False, message="No file content provided")

        if len(contents) > settings.MAX_FILE_SIZE:
            max_mb = settings.MAX_FILE_SIZE // (1024 * 1024)
            return ApiResponse(
                success=False,
                message=f"File too large. Maximum size is {max_mb}MB",
            )

        ext = _detect_file_extension(effective_filename)

        records: list[dict]
        if ext == ".csv":
            records = _parse_csv_bytes(contents)
            records = [{_normalize_key(k): v for k, v in row.items()} for row in records]
        elif ext in {".xlsx", ".xls"}:
            records = _parse_excel_bytes(contents)
        else:
            if contents[:2] == b"PK":
                records = _parse_excel_bytes(contents)
            else:
                try:
                    records = _parse_csv_bytes(contents)
                    records = [{_normalize_key(k): v for k, v in row.items()} for row in records]
                except Exception as e:
                    raise ValueError(
                        "Unsupported file format. Provide .csv or .xlsx (or send filename via X-Filename/filename)."
                    ) from e

        if not records:
            return ApiResponse(success=False, message="No rows found in the uploaded file")

        inserted = 0
        skipped = 0
        skipped_rows: list[dict] = []
        errors: list[dict] = []

        for idx, record in enumerate(records, start=2):
            row_number = idx
            row = {
                _normalize_key(k): v
                for k, v in (record or {}).items()
                if k is not None
            }

            try:
                name = _parse_optional_str(row.get("name"))
                if not name:
                    raise ValueError("Missing required field: name")

                category_id = _parse_optional_int(row.get("category_id"), field_name="category_id")
                category_slug = _parse_optional_str(row.get("category_slug"))
                category_name = _parse_optional_str(row.get("category_name"))

                category = None
                if category_id is not None:
                    category = await category_repo.get_by_id(category_id)
                elif category_slug:
                    category = await category_repo.get_by_slug(slugify(category_slug))
                elif category_name:
                    category = await category_repo.get_by_slug(slugify(category_name))

                if not category:
                    raise ValueError(
                        "Missing or invalid category. Provide an existing category_id, or an existing "
                        "category_slug/category_name (did you upload categories first?). "
                        f"Received category_id={category_id}, category_slug={category_slug}, category_name={category_name}"
                    )

                base_price = _parse_required_float(row.get("base_price"), field_name="base_price")
                sale_price = _parse_optional_float(row.get("sale_price"), field_name="sale_price")
                cost_price = _parse_optional_float(row.get("cost_price"), field_name="cost_price")

                currency = (_parse_optional_str(row.get("currency")) or "INR").upper()
                tax_rate = _parse_optional_float(row.get("tax_rate"), field_name="tax_rate")
                weight_grams = _parse_optional_int(row.get("weight_grams"), field_name="weight_grams")

                sku = _parse_optional_str(row.get("sku"))
                description = _parse_optional_str(row.get("description"))
                short_desc = _parse_optional_str(row.get("short_desc"))
                brand = _parse_optional_str(row.get("brand"))
                tags = _parse_optional_json_dict(row.get("tags"), field_name="tags")
                meta_title = _parse_optional_str(row.get("meta_title"))
                meta_desc = _parse_optional_str(row.get("meta_desc"))

                is_active = _parse_optional_bool(row.get("is_active"), field_name="is_active", default=True)
                is_featured = _parse_optional_bool(
                    row.get("is_featured"), field_name="is_featured", default=False
                )

                image_url = _parse_optional_str(row.get("image_url"))
                stock = _parse_optional_int(row.get("stock"), field_name="stock")

                payload = ProductCreate(
                    category_id=category.id,
                    name=name,
                    description=description,
                    short_desc=short_desc,
                    sku=sku,
                    base_price=base_price,
                    sale_price=sale_price,
                    cost_price=cost_price,
                    currency=currency,
                    tax_rate=tax_rate if tax_rate is not None else 18.00,
                    weight_grams=weight_grams,
                    brand=brand,
                    tags=tags,
                    meta_title=meta_title,
                    meta_desc=meta_desc,
                    is_active=is_active,
                    is_featured=is_featured,
                )

                async with db.begin_nested():
                    product = await service.create_product(payload)

                    if image_url:
                        await service.add_image(
                            product.id,
                            ProductImageCreate(
                                url=image_url,
                                alt_text=name,
                                is_primary=True,
                                sort_order=0,
                            ),
                        )

                    if stock is not None:
                        await inventory_service.adjust_stock(
                            product_id=product.id,
                            variant_id=None,
                            adjustment=stock,
                            reason="Bulk upload initial stock",
                        )

                inserted += 1
            except IntegrityError as e:
                skipped += 1
                skipped_rows.append({"row": row_number, "name": row.get("name"), "error": str(e.orig)})
            except Exception as e:
                errors.append({"row": row_number, "name": row.get("name"), "error": str(e)})

        return ApiResponse(
            success=True,
            message="Product bulk upload processed",
            data={
                "inserted": inserted,
                "skipped": skipped,
                "failed": len(errors),
                "skipped_rows": skipped_rows,
                "errors": errors,
            },
        )
    except Exception as e:
        return ApiResponse(success=False, message=f"Error during bulk upload: {str(e)}")
