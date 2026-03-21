"""API routes for products module.

Production-grade router with comprehensive endpoints for:
- Admin: Product CRUD, variants, images, attributes, tags
- Admin: Brand management, delivery options, bundles
- Admin: Bulk operations (upload, export)
- User: Product browsing, search, filtering
- Public: Featured products, product details
"""

from __future__ import annotations

from fastapi import APIRouter, Depends, Query, File, UploadFile, Path, Form
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional, List
import json

from db.session import get_db
from dependencies import get_current_admin, get_current_user
from core.responses import (
    success_response,
    created_response,
    deleted_response,
    paginated_response,
)
from core.exceptions import BadRequestException
from utils.pagination import PaginationParams, PaginationParamsDep

from modules.products.service import ProductService
from modules.products.schemas import (
    ProductCreate,
    ProductUpdate,
    ProductImageCreate,
    ProductImageUpdate,
    ProductVariantCreate,
    ProductVariantUpdate,
    ProductType,
    ProductFilterOptions,
    ProductSortOptions,
)


# ═════════════════════════════════════════════════════════════════════════════
#  ADMIN ROUTER
# ═════════════════════════════════════════════════════════════════════════════

admin_router = APIRouter(
    prefix="/admin/products",
    tags=["Admin – Products"],
    dependencies=[Depends(get_current_admin)],
)


# ─────────────────────────────────────────────────────────────────────────────
#  PRODUCT CRUD (ADMIN)
# ─────────────────────────────────────────────────────────────────────────────

@admin_router.post("/", status_code=201)
async def admin_create_product(
    payload: ProductCreate,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_admin),
):
    """Create a new product.

    **Required permissions:** Admin

    **Features:**
    - Creates product with optional initial images, variants, attributes, tags
    - Auto-generates unique slug from product name
    - Validates category and brand existence
    - Handles base64 image uploads
    """
    service = ProductService(db)
    product = await service.create_product(payload)
    return created_response(
        data=product.model_dump(mode="json"),
        message="Product created successfully",
    )


@admin_router.get("/")
async def admin_list_products(
    pagination: PaginationParams = Depends(PaginationParamsDep),
    category_id: Optional[int] = Query(None, gt=0, description="Filter by category"),
    brand_id: Optional[int] = Query(None, gt=0, description="Filter by brand"),
    product_type: Optional[ProductType] = Query(None, description="Filter by product type"),
    search: Optional[str] = Query(None, max_length=100, description="Search in name/description"),
    min_price: Optional[float] = Query(None, ge=0, description="Minimum price"),
    max_price: Optional[float] = Query(None, ge=0, description="Maximum price"),
    is_featured: Optional[bool] = Query(None, description="Filter by featured status"),
    is_customizable: Optional[bool] = Query(None, description="Filter by customizable"),
    is_active: Optional[bool] = Query(None, description="Filter by active status"),
    sort_by: str = Query("created_at", enum=[
        "created_at", "updated_at", "name", "base_price",
        "sale_price", "rating_avg", "rating_count"
    ]),
    sort_order: str = Query("desc", enum=["asc", "desc"]),
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_admin),
):
    """List all products with pagination and filters.

    **Required permissions:** Admin

    **Filter options:**
    - Category, brand, product type
    - Price range
    - Featured, customizable, active status
    - Text search
    """
    service = ProductService(db)
    result = await service.list_products(
        pagination=pagination,
        category_id=category_id,
        brand_id=brand_id,
        product_type=product_type,
        search=search,
        min_price=min_price,
        max_price=max_price,
        is_featured=is_featured,
        is_customizable=is_customizable,
        sort_by=sort_by,
        sort_order=sort_order,
    )
    return paginated_response(
        items=[item.model_dump(mode="json") for item in result.items],
        page=result.page,
        page_size=result.page_size,
        total=result.total,
        message="Products retrieved successfully",
    )


@admin_router.get("/{product_id}")
async def admin_get_product(
    product_id: int = Path(..., gt=0, description="Product ID"),
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_admin),
):
    """Get a specific product with all relations.

    **Required permissions:** Admin

    **Includes:**
    - Images, variants, attributes, tags
    - Delivery options, bundle items, related products
    - Stock information
    """
    service = ProductService(db)
    product = await service.get_product(product_id)
    return success_response(
        data=product.model_dump(mode="json"),
        message="Product retrieved successfully",
    )


@admin_router.get("/uid/{uid}")
async def admin_get_product_by_uid(
    uid: str = Path(..., min_length=1, max_length=5, description="Product UID"),
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_admin),
):
    """Get a product by UID.

    **Required permissions:** Admin
    """
    service = ProductService(db)
    product = await service.get_product_by_uid(uid)
    return success_response(
        data=product.model_dump(mode="json"),
        message="Product retrieved successfully",
    )


@admin_router.get("/sku/{sku}")
async def admin_get_product_by_sku(
    sku: str = Path(..., min_length=1, description="Product SKU"),
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_admin),
):
    """Get a product by SKU.

    **Required permissions:** Admin
    """
    service = ProductService(db)
    product = await service.get_product_by_sku(sku)
    return success_response(
        data=product.model_dump(mode="json"),
        message="Product retrieved successfully",
    )


@admin_router.put("/{product_id}")
async def admin_update_product(
    product_id: int = Path(..., gt=0, description="Product ID"),
    payload: ProductUpdate = ...,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_admin),
):
    """Update an existing product.

    **Required permissions:** Admin

    **Updatable fields:**
    - All product details (name, price, description, etc.)
    - Category, brand
    - Flags (is_active, is_featured, is_customizable)
    """
    service = ProductService(db)
    product = await service.update_product(product_id, payload)
    return success_response(
        data=product.model_dump(mode="json"),
        message="Product updated successfully",
    )


@admin_router.put("/uid/{uid}")
async def admin_update_product_by_uid(
    uid: str = Path(..., min_length=1, max_length=5, description="Product UID"),
    payload: ProductUpdate = ...,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_admin),
):
    """Update a product by UID.

    **Required permissions:** Admin
    """
    service = ProductService(db)
    product = await service.update_product_by_uid(uid, payload)
    return success_response(
        data=product.model_dump(mode="json"),
        message="Product updated successfully",
    )


@admin_router.delete("/{product_id}", status_code=200)
async def admin_delete_product(
    product_id: int = Path(..., gt=0, description="Product ID"),
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_admin),
):
    """Soft delete a product.

    **Required permissions:** Admin

    **Note:** This marks the product as deleted but doesn't remove it from database.
    """
    service = ProductService(db)
    await service.delete_product(product_id)
    return deleted_response(message="Product deleted successfully")


@admin_router.delete("/uid/{uid}", status_code=200)
async def admin_delete_product_by_uid(
    uid: str = Path(..., min_length=1, max_length=5, description="Product UID"),
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_admin),
):
    """Delete a product by UID.

    **Required permissions:** Admin
    """
    service = ProductService(db)
    await service.delete_product_by_uid(uid)
    return deleted_response(message="Product deleted successfully")


@admin_router.post("/{product_id}/restore", status_code=200)
async def admin_restore_product(
    product_id: int = Path(..., gt=0, description="Product ID"),
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_admin),
):
    """Restore a soft-deleted product.

    **Required permissions:** Admin
    """
    service = ProductService(db)
    product = await service.restore_product(product_id)
    return success_response(
        data=product.model_dump(mode="json"),
        message="Product restored successfully",
    )


@admin_router.post("/{product_id}/toggle-featured", status_code=200)
async def admin_toggle_featured(
    product_id: int = Path(..., gt=0, description="Product ID"),
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_admin),
):
    """Toggle the featured status of a product.

    **Required permissions:** Admin
    """
    service = ProductService(db)
    product = await service.toggle_featured_status(product_id)
    return success_response(
        data=product.model_dump(mode="json"),
        message=f"Product {'featured' if product.is_featured else 'unfeatured'}",
    )


# ─────────────────────────────────────────────────────────────────────────────
#  PRODUCT IMAGE MANAGEMENT (ADMIN)
# ─────────────────────────────────────────────────────────────────────────────

@admin_router.post("/{product_id}/images", status_code=201)
async def admin_add_product_image(
    product_id: int = Path(..., gt=0, description="Product ID"),
    payload: ProductImageCreate = ...,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_admin),
):
    """Add an image to a product.

    **Required permissions:** Admin

    **Features:**
    - Accepts URL or base64 data URI
    - Can set as primary image
    - Supports variant-specific images
    """
    service = ProductService(db)
    image = await service.add_image(product_id, payload)
    return created_response(
        data=image.model_dump(mode="json"),
        message="Product image added successfully",
    )


@admin_router.put("/images/{image_id}")
async def admin_update_product_image(
    image_id: int = Path(..., gt=0, description="Image ID"),
    payload: ProductImageUpdate = ...,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_admin),
):
    """Update a product image.

    **Required permissions:** Admin
    """
    service = ProductService(db)
    image = await service.update_image(image_id, payload)
    return success_response(
        data=image.model_dump(mode="json"),
        message="Product image updated successfully",
    )


@admin_router.delete("/images/{image_id}", status_code=200)
async def admin_delete_product_image(
    image_id: int = Path(..., gt=0, description="Image ID"),
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_admin),
):
    """Delete a product image.

    **Required permissions:** Admin
    """
    service = ProductService(db)
    await service.delete_image(image_id)
    return deleted_response(message="Product image deleted successfully")


@admin_router.post("/{product_id}/images/{image_id}/set-primary", status_code=200)
async def admin_set_primary_image(
    product_id: int = Path(..., gt=0, description="Product ID"),
    image_id: int = Path(..., gt=0, description="Image ID"),
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_admin),
):
    """Set an image as the primary image for a product.

    **Required permissions:** Admin
    """
    service = ProductService(db)
    product = await service.set_primary_image(product_id, image_id)
    return success_response(
        data=product.model_dump(mode="json"),
        message="Primary image updated successfully",
    )


# ─────────────────────────────────────────────────────────────────────────────
#  PRODUCT VARIANT MANAGEMENT (ADMIN)
# ─────────────────────────────────────────────────────────────────────────────

@admin_router.post("/{product_id}/variants", status_code=201)
async def admin_add_product_variant(
    product_id: int = Path(..., gt=0, description="Product ID"),
    payload: ProductVariantCreate = ...,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_admin),
):
    """Add a variant to a product.

    **Required permissions:** Admin

    **Features:**
    - Creates variant with attributes (size, color, etc.)
    - Auto-manages default variant
    - Validates SKU uniqueness
    """
    service = ProductService(db)
    variant = await service.add_variant(product_id, payload)
    return created_response(
        data=variant.model_dump(mode="json"),
        message="Product variant added successfully",
    )


@admin_router.get("/variants/{variant_id}")
async def admin_get_product_variant(
    variant_id: int = Path(..., gt=0, description="Variant ID"),
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_admin),
):
    """Get a product variant by ID.

    **Required permissions:** Admin
    """
    service = ProductService(db)
    variant = await service.get_variant(variant_id)
    return success_response(
        data=variant.model_dump(mode="json"),
        message="Product variant retrieved successfully",
    )


@admin_router.get("/variants/uid/{uid}")
async def admin_get_product_variant_by_uid(
    uid: str = Path(..., min_length=1, max_length=5, description="Variant UID"),
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_admin),
):
    """Get a product variant by UID.

    **Required permissions:** Admin
    """
    service = ProductService(db)
    variant = await service.get_variant_by_uid(uid)
    return success_response(
        data=variant.model_dump(mode="json"),
        message="Product variant retrieved successfully",
    )


@admin_router.put("/variants/{variant_id}")
async def admin_update_product_variant(
    variant_id: int = Path(..., gt=0, description="Variant ID"),
    payload: ProductVariantUpdate = ...,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_admin),
):
    """Update a product variant.

    **Required permissions:** Admin
    """
    service = ProductService(db)
    variant = await service.update_variant(variant_id, payload)
    return success_response(
        data=variant.model_dump(mode="json"),
        message="Product variant updated successfully",
    )


@admin_router.delete("/variants/{variant_id}", status_code=200)
async def admin_delete_product_variant(
    variant_id: int = Path(..., gt=0, description="Variant ID"),
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_admin),
):
    """Delete a product variant.

    **Required permissions:** Admin
    """
    service = ProductService(db)
    await service.delete_variant(variant_id)
    return deleted_response(message="Product variant deleted successfully")


# ─────────────────────────────────────────────────────────────────────────────
#  FEATURED PRODUCTS (ADMIN)
# ─────────────────────────────────────────────────────────────────────────────

@admin_router.get("/featured/list")
async def admin_list_featured_products(
    pagination: PaginationParams = Depends(PaginationParamsDep),
    category_id: Optional[int] = Query(None, gt=0, description="Filter by category"),
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_admin),
):
    """List featured products.

    **Required permissions:** Admin
    """
    service = ProductService(db)
    result = await service.get_featured_products(
        pagination=pagination,
        category_id=category_id,
    )
    return paginated_response(
        items=[item.model_dump(mode="json") for item in result.items],
        page=result.page,
        page_size=result.page_size,
        total=result.total,
        message="Featured products retrieved successfully",
    )


# ═════════════════════════════════════════════════════════════════════════════
#  USER ROUTER
# ═════════════════════════════════════════════════════════════════════════════

user_router = APIRouter(
    prefix="/products",
    tags=["Products"],
)


# ─────────────────────────────────────────────────────────────────────────────
#  PRODUCT BROWSING (USER)
# ─────────────────────────────────────────────────────────────────────────────

@user_router.get("/")
async def list_products(
    pagination: PaginationParams = Depends(PaginationParamsDep),
    category_id: Optional[int] = Query(None, gt=0, description="Filter by category"),
    brand_id: Optional[int] = Query(None, gt=0, description="Filter by brand"),
    product_type: Optional[ProductType] = Query(None, description="Filter by product type"),
    search: Optional[str] = Query(None, max_length=100, description="Search in name/description"),
    min_price: Optional[float] = Query(None, ge=0, description="Minimum price"),
    max_price: Optional[float] = Query(None, ge=0, description="Maximum price"),
    is_featured: Optional[bool] = Query(None, description="Filter featured products"),
    is_customizable: Optional[bool] = Query(None, description="Filter customizable products"),
    occasions: Optional[str] = Query(None, description="Filter by occasions (comma-separated)"),
    sort_by: str = Query("created_at", enum=[
        "created_at", "updated_at", "name", "base_price",
        "sale_price", "rating_avg", "rating_count"
    ]),
    sort_order: str = Query("desc", enum=["asc", "desc"]),
    db: AsyncSession = Depends(get_db),
):
    """List products with pagination and filters.

    **Authentication:** Optional (public endpoint)

    **Filter options:**
    - Category, brand, product type
    - Price range
    - Featured, customizable
    - Occasions (comma-separated values)
    - Text search
    """
    service = ProductService(db)

    # Parse occasions
    occasions_list = None
    if occasions:
        occasions_list = [o.strip() for o in occasions.split(",")]

    result = await service.list_products(
        pagination=pagination,
        category_id=category_id,
        brand_id=brand_id,
        product_type=product_type,
        search=search,
        min_price=min_price,
        max_price=max_price,
        is_featured=is_featured,
        is_customizable=is_customizable,
        occasions=occasions_list,
        sort_by=sort_by,
        sort_order=sort_order,
    )

    return paginated_response(
        items=[item.model_dump(mode="json") for item in result.items],
        page=result.page,
        page_size=result.page_size,
        total=result.total,
        message="Products retrieved successfully",
    )


@user_router.get("/{product_id}")
async def get_product(
    product_id: int = Path(..., gt=0, description="Product ID"),
    db: AsyncSession = Depends(get_db),
):
    """Get a specific product with all details.

    **Authentication:** Optional (public endpoint)

    **Includes:**
    - Images, variants, attributes
    - Stock information
    - Related products
    """
    service = ProductService(db)
    try:
        product = await service.get_product(product_id)
        return success_response(
            data=product.model_dump(mode="json"),
            message="Product retrieved successfully",
        )
    except NotFoundException as e:
        return success_response(
            data=None,
            message=str(e),
        )


@user_router.get("/uid/{uid}")
async def get_product_by_uid(
    uid: str = Path(..., min_length=1, max_length=5, description="Product UID"),
    db: AsyncSession = Depends(get_db),
):
    """Get a product by UID.

    **Authentication:** Optional (public endpoint)
    """
    service = ProductService(db)
    try:
        product = await service.get_product_by_uid(uid)
        return success_response(
            data=product.model_dump(mode="json"),
            message="Product retrieved successfully",
        )
    except NotFoundException as e:
        return success_response(
            data=None,
            message=str(e),
        )


@user_router.get("/slug/{slug}")
async def get_product_by_slug(
    slug: str = Path(..., min_length=1, description="Product slug"),
    db: AsyncSession = Depends(get_db),
):
    """Get a product by slug.

    **Authentication:** Optional (public endpoint)

    Useful for SEO-friendly URLs.
    """
    service = ProductService(db)
    try:
        product = await service.get_product_by_slug(slug)
        return success_response(
            data=product.model_dump(mode="json"),
            message="Product retrieved successfully",
        )
    except NotFoundException as e:
        return success_response(
            data=None,
            message=str(e),
        )


# ─────────────────────────────────────────────────────────────────────────────
#  FEATURED PRODUCTS (USER)
# ─────────────────────────────────────────────────────────────────────────────

@user_router.get("/featured")
async def get_featured_products(
    pagination: PaginationParams = Depends(PaginationParamsDep),
    category_id: Optional[int] = Query(None, gt=0, description="Filter by category"),
    db: AsyncSession = Depends(get_db),
):
    """Get featured products.

    **Authentication:** Optional (public endpoint)
    """
    service = ProductService(db)
    result = await service.get_featured_products(
        pagination=pagination,
        category_id=category_id,
    )
    return paginated_response(
        items=[item.model_dump(mode="json") for item in result.items],
        page=result.page,
        page_size=result.page_size,
        total=result.total,
        message="Featured products retrieved successfully",
    )


# ─────────────────────────────────────────────────────────────────────────────
#  SEARCH (USER)
# ─────────────────────────────────────────────────────────────────────────────

@user_router.get("/search")
async def search_products(
    q: str = Query(..., min_length=2, max_length=100, description="Search query"),
    pagination: PaginationParams = Depends(PaginationParamsDep),
    db: AsyncSession = Depends(get_db),
):
    """Search products by name, description, or SKU.

    **Authentication:** Optional (public endpoint)
    """
    service = ProductService(db)
    products, total = await service.repo.search_products(q, pagination)

    items = []
    for product in products:
        summary = await service._product_to_summary(product)
        items.append(summary)

    total_pages = (total + pagination.page_size - 1) // pagination.page_size if pagination.page_size > 0 else 0

    return paginated_response(
        items=[item.model_dump(mode="json") for item in items],
        page=pagination.page,
        page_size=pagination.page_size,
        total=total,
        message="Search results retrieved successfully",
    )


# ═════════════════════════════════════════════════════════════════════════════
#  PUBLIC ROUTER (No authentication)
# ═════════════════════════════════════════════════════════════════════════════

public_router = APIRouter(
    prefix="/public/products",
    tags=["Public – Products"],
)


@public_router.get("/categories/{category_id}")
async def get_products_by_category(
    category_id: int = Path(..., gt=0, description="Category ID"),
    pagination: PaginationParams = Depends(PaginationParamsDep),
    db: AsyncSession = Depends(get_db),
):
    """Get products by category.

    **Authentication:** None (public endpoint)
    """
    service = ProductService(db)
    result = await service.list_products(
        pagination=pagination,
        category_id=category_id,
        is_active=True,
    )
    return paginated_response(
        items=[item.model_dump(mode="json") for item in result.items],
        page=result.page,
        page_size=result.page_size,
        total=result.total,
        message="Products retrieved successfully",
    )


@public_router.get("/brands/{brand_id}")
async def get_products_by_brand(
    brand_id: int = Path(..., gt=0, description="Brand ID"),
    pagination: PaginationParams = Depends(PaginationParamsDep),
    db: AsyncSession = Depends(get_db),
):
    """Get products by brand.

    **Authentication:** None (public endpoint)
    """
    service = ProductService(db)
    products, total = await service.repo.get_products_by_brand(
        brand_id=brand_id,
        pagination=pagination,
    )

    items = []
    for product in products:
        summary = await service._product_to_summary(product)
        items.append(summary)

    total_pages = (total + pagination.page_size - 1) // pagination.page_size if pagination.page_size > 0 else 0

    return paginated_response(
        items=[item.model_dump(mode="json") for item in items],
        page=pagination.page,
        page_size=pagination.page_size,
        total=total,
        message="Products retrieved successfully",
    )


@public_router.get("/customizable")
async def get_customizable_products(
    pagination: PaginationParams = Depends(PaginationParamsDep),
    db: AsyncSession = Depends(get_db),
):
    """Get all customizable products.

    **Authentication:** None (public endpoint)
    """
    service = ProductService(db)
    result = await service.list_products(
        pagination=pagination,
        is_customizable=True,
        is_active=True,
    )
    return paginated_response(
        items=[item.model_dump(mode="json") for item in result.items],
        page=result.page,
        page_size=result.page_size,
        total=result.total,
        message="Customizable products retrieved successfully",
    )


# ═════════════════════════════════════════════════════════════════════════════
#  BULK UPLOAD (ADMIN)
# ═════════════════════════════════════════════════════════════════════════════

@admin_router.post("/bulk-upload")
async def bulk_upload_products(
    file: UploadFile = File(..., description="CSV or Excel file with product data"),
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_admin),
):
    """Bulk upload products from CSV or Excel file.

    **Required permissions:** Admin

    **Expected columns:**
    - name (required)
    - category_id or category_slug (required)
    - base_price (required)
    - description, short_desc
    - sale_price, cost_price
    - sku, brand
    - weight_grams, tax_rate
    - is_active, is_featured
    - image_url
    - stock

    **Response:**
    - inserted: Number of products inserted
    - skipped: Number of products skipped (duplicates)
    - failed: Number of failed rows
    - errors: Detailed error information
    """
    from modules.categories.repository import CategoryRepository
    from modules.inventory.service import InventoryService
    from core.config import settings
    from slugify import slugify
    import pandas as pd
    import csv
    import io
    from pathlib import Path
    from sqlalchemy.exc import IntegrityError

    service = ProductService(db)
    category_repo = CategoryRepository(db)
    inventory_service = InventoryService(db)

    try:
        # Read file contents
        contents = await file.read()

        if len(contents) > settings.MAX_FILE_SIZE:
            max_mb = settings.MAX_FILE_SIZE // (1024 * 1024)
            raise BadRequestException(f"File too large. Maximum size is {max_mb}MB")

        # Detect file type and parse
        ext = Path(file.filename or "").suffix.lower()
        records: list[dict]

        if ext == ".csv":
            text = contents.decode("utf-8-sig")
            reader = csv.DictReader(io.StringIO(text))
            records = list(reader)
        elif ext in [".xlsx", ".xls"]:
            df = pd.read_excel(io.BytesIO(contents))
            records = df.to_dict(orient="records")
        else:
            raise BadRequestException("Unsupported file format. Please use CSV or Excel.")

        if not records:
            raise BadRequestException("No data found in file")

        # Process records
        inserted = 0
        skipped = 0
        errors = []
        skipped_rows = []

        for idx, record in enumerate(records, start=2):
            row_number = idx
            try:
                # Normalize keys
                row = {str(k).strip().lower().replace(" ", "_"): v for k, v in (record or {}).items()}

                # Validate required fields
                name = str(row.get("name", "")).strip()
                if not name:
                    raise ValueError("Missing required field: name")

                base_price = float(row.get("base_price", 0))
                if base_price <= 0:
                    raise ValueError("base_price must be positive")

                # Get category
                category_id = row.get("category_id")
                category_slug = row.get("category_slug")
                category_name = row.get("category_name")

                category = None
                if category_id:
                    category = await category_repo.get_by_id(int(category_id))
                elif category_slug:
                    category = await category_repo.get_by_slug(slugify(str(category_slug)))
                elif category_name:
                    category = await category_repo.get_by_slug(slugify(str(category_name)))

                if not category:
                    raise ValueError(f"Category not found: {category_id or category_slug or category_name}")

                # Create product payload
                payload = ProductCreate(
                    category_id=category.id,
                    name=name,
                    description=str(row.get("description", "")).strip() or None,
                    short_desc=str(row.get("short_desc", "")).strip() or None,
                    sku=str(row.get("sku", "")).strip() or None,
                    base_price=base_price,
                    sale_price=float(row.get("sale_price")) if row.get("sale_price") else None,
                    cost_price=float(row.get("cost_price")) if row.get("cost_price") else None,
                    currency=str(row.get("currency", "INR")).upper(),
                    tax_rate=float(row.get("tax_rate", 18.0)),
                    weight_grams=int(row["weight_grams"]) if row.get("weight_grams") else None,
                    brand=str(row.get("brand", "")).strip() or None,
                    is_active=str(row.get("is_active", "true")).lower() in ["true", "1", "yes"],
                    is_featured=str(row.get("is_featured", "false")).lower() in ["true", "1", "yes"],
                )

                # Create product
                async with db.begin_nested():
                    product = await service.create_product(payload)

                    # Add image if provided
                    image_url = row.get("image_url")
                    if image_url:
                        await service.add_image(
                            product.id,
                            ProductImageCreate(
                                url=str(image_url).strip(),
                                alt_text=name,
                                is_primary=True,
                            ),
                        )

                    # Add initial stock if provided
                    stock = int(row["stock"]) if row.get("stock") else None
                    if stock:
                        try:
                            await inventory_service.adjust_stock(
                                product_uid=product.uid,
                                variant_uid=None,
                                adjustment=stock,
                                reason="Bulk upload initial stock",
                            )
                        except Exception:
                            pass  # Inventory might not be configured

                inserted += 1

            except IntegrityError as e:
                skipped += 1
                skipped_rows.append({
                    "row": row_number,
                    "name": row.get("name"),
                    "error": str(e.orig) if hasattr(e, "orig") else str(e),
                })
            except Exception as e:
                errors.append({
                    "row": row_number,
                    "name": row.get("name"),
                    "error": str(e),
                })

        return success_response(
            data={
                "inserted": inserted,
                "skipped": skipped,
                "failed": len(errors),
                "skipped_rows": skipped_rows,
                "errors": errors,
            },
            message="Bulk upload completed",
        )

    except BadRequestException:
        raise
    except Exception as e:
        raise BadRequestException(f"Bulk upload failed: {str(e)}")


# Import NotFoundException for user router
from core.exceptions import NotFoundException


# ═════════════════════════════════════════════════════════════════════════════
#  COMBINED ROUTER (for main.py compatibility)
# ═════════════════════════════════════════════════════════════════════════════

# Create a combined router that includes all sub-routers
# This is for backward compatibility with main.py
router = APIRouter()
router.include_router(admin_router)
router.include_router(user_router)
router.include_router(public_router)
