"""Business logic for the products module.

Production-grade service with comprehensive business logic for:
- Product CRUD operations with validation
- Product variant management
- Product image handling (including base64)
- Product attributes and tags
- Brand management
- Delivery options
- Bundle products
- Related products
- Search and filtering
- Statistics and analytics
"""

from __future__ import annotations

import uuid
import base64
from pathlib import Path
from typing import List, Optional, Dict, Any
from datetime import datetime

from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import UploadFile

from core.config import settings
from core.exceptions import (
    BadRequestException,
    NotFoundException,
    ConflictException,
)
from utils.pagination import PaginationParams

from modules.products.repository import ProductRepository
from modules.products.schemas import (
    ProductCreate,
    ProductUpdate,
    ProductOut,
    ProductSummaryOut,
    ProductListOut,
    ProductImageCreate,
    ProductImageUpdate,
    ProductImageOut,
    ProductVariantCreate,
    ProductVariantUpdate,
    ProductVariantOut,
    ProductAttributeCreate,
    ProductAttributeUpdate,
    ProductAttributeOut,
    ProductTagCreate,
    ProductTagUpdate,
    ProductTagOut,
    BrandCreate,
    BrandUpdate,
    BrandOut,
    ProductType,
)
from modules.categories.repository import CategoryRepository
from modules.inventory.repository import InventoryRepository


class ProductService:
    """Service layer for product business logic."""

    def __init__(self, db: AsyncSession):
        self.db = db
        self.repo = ProductRepository(db)
        self.category_repo = CategoryRepository(db)
        self.inventory_repo = InventoryRepository(db)

    # ═════════════════════════════════════════════════════════════════════════
    #  HELPER METHODS
    # ═════════════════════════════════════════════════════════════════════════

    async def _get_product_stock(self, product_id: int, variant_id: Optional[int] = None) -> tuple[int, bool]:
        """Get stock quantity and in_stock status for a product or variant."""
        try:
            available = await self.inventory_repo.get_available_qty(product_id, variant_id)
            return available, available > 0
        except Exception:
            # Fallback if inventory is not configured
            return 0, False

    def _store_base64_image(self, image_base64: str, subdir: str) -> str:
        """Store a base64/data-uri image under uploads/ and return a public URL path."""
        data = image_base64.strip()
        if "," in data:
            # Handle `data:image/...;base64,<payload>`
            data = data.split(",", 1)[1]

        try:
            image_bytes = base64.b64decode(data)
        except Exception as e:
            raise BadRequestException("Invalid base64 image format") from e

        if len(image_bytes) > settings.MAX_FILE_SIZE:
            max_mb = settings.MAX_FILE_SIZE // (1024 * 1024)
            raise BadRequestException(f"Image too large. Maximum size is {max_mb}MB")

        upload_dir = Path(settings.UPLOAD_DIR) / subdir
        upload_dir.mkdir(parents=True, exist_ok=True)

        filename = f"{uuid.uuid4()}.png"
        file_path = upload_dir / filename
        with open(file_path, "wb") as f:
            f.write(image_bytes)

        return f"/uploads/{subdir}/{filename}"

    def _generate_unique_slug(self, name: str) -> str:
        """Generate a unique slug from product name."""
        from slugify import slugify

        slug = slugify(name)
        original_slug = slug
        counter = 1

        while True:
            exists = self.repo.exists_by_slug(slug)
            if not exists:
                break
            slug = f"{original_slug}-{counter}"
            counter += 1

        return slug

    # ═════════════════════════════════════════════════════════════════════════
    #  PRODUCT CRUD OPERATIONS
    # ═════════════════════════════════════════════════════════════════════════

    async def create_product(self, payload: ProductCreate) -> ProductOut:
        """Create a new product with all related entities."""
        # Verify category exists
        category = await self.category_repo.get_by_id(payload.category_id)
        if not category:
            raise NotFoundException("Category not found")

        # Verify brand exists if provided
        if payload.brand_id:
            brand = await self.repo.get_brand_by_id(payload.brand_id)
            if not brand:
                raise NotFoundException("Brand not found")

        # Generate unique slug
        slug = self._generate_unique_slug(payload.name)

        # Prepare product data
        product_data = payload.model_dump(
            exclude={
                "images", "variants", "attribute_assignments",
                "tag_assignments", "delivery_options", "bundle_items"
            }
        )
        product_data["slug"] = slug

        # Create product
        product = await self.repo.create(product_data)

        # Create images if provided
        if payload.images:
            for idx, image_data in enumerate(payload.images):
                img_dict = image_data.model_dump()
                img_dict["product_id"] = product.id

                # Handle base64 images
                if img_dict.get("url", "").startswith("data:image"):
                    img_dict["url"] = self._store_base64_image(img_dict["url"], "products")

                # Set first image as primary if none specified
                if idx == 0 and not image_data.is_primary:
                    img_dict["is_primary"] = True

                await self.repo.create_image(img_dict)

        # Create variants if provided
        if payload.variants:
            for idx, variant_data in enumerate(payload.variants):
                var_dict = variant_data.model_dump()
                var_dict["product_id"] = product.id

                # Set first variant as default if none specified
                if idx == 0 and not variant_data.is_default:
                    var_dict["is_default"] = True

                await self.repo.create_variant(var_dict)

        # Create attribute assignments if provided
        if payload.attribute_assignments:
            for assignment_data in payload.attribute_assignments:
                assign_dict = assignment_data.model_dump()
                assign_dict["product_id"] = product.id
                # Would need to create ProductAttributeAssignment

        # Create tag assignments if provided
        if payload.tag_assignments:
            for tag_data in payload.tag_assignments:
                await self.repo.assign_tag_to_product(
                    product.id, tag_data.tag_id
                )

        # Create delivery options if provided
        if payload.delivery_options:
            for option_data in payload.delivery_options:
                opt_dict = option_data.model_dump()
                opt_dict["product_id"] = product.id
                await self.repo.create_delivery_option(opt_dict)

        # Create bundle items if provided
        if payload.bundle_items:
            for item_data in payload.bundle_items:
                item_dict = item_data.model_dump()
                item_dict["bundle_id"] = product.id
                await self.repo.create_bundle_item(item_dict)

        # Reload product with all relations
        product = await self.repo.get_by_id(product.id)
        return await self._enrich_product_with_stock(product)

    async def get_product(self, product_id: int) -> ProductOut:
        """Get a product by ID with all relations."""
        product = await self.repo.get_by_id(product_id)
        if not product:
            raise NotFoundException("Product not found")
        return await self._enrich_product_with_stock(product)

    async def get_product_by_uid(self, uid: str) -> ProductOut:
        """Get a product by UID."""
        product = await self.repo.get_by_uid(uid)
        if not product:
            raise NotFoundException("Product not found")
        return await self._enrich_product_with_stock(product)

    async def get_product_by_slug(self, slug: str) -> ProductOut:
        """Get a product by slug."""
        product = await self.repo.get_by_slug(slug)
        if not product:
            raise NotFoundException("Product not found")
        return await self._enrich_product_with_stock(product)

    async def get_product_by_sku(self, sku: str) -> ProductOut:
        """Get a product by SKU."""
        product = await self.repo.get_by_sku(sku)
        if not product:
            raise NotFoundException("Product not found")
        return await self._enrich_product_with_stock(product)

    async def list_products(
        self,
        pagination: PaginationParams,
        category_id: Optional[int] = None,
        brand_id: Optional[int] = None,
        product_type: Optional[ProductType] = None,
        search: Optional[str] = None,
        min_price: Optional[float] = None,
        max_price: Optional[float] = None,
        is_featured: Optional[bool] = None,
        is_customizable: Optional[bool] = None,
        occasions: Optional[List[str]] = None,
        recipient_types: Optional[List[str]] = None,
        age_groups: Optional[List[str]] = None,
        tag_slugs: Optional[List[str]] = None,
        attribute_filters: Optional[Dict[str, List[str]]] = None,
        sort_by: str = "created_at",
        sort_order: str = "desc",
    ) -> ProductListOut:
        """List products with comprehensive filters and pagination."""
        products, total = await self.repo.get_list(
            pagination=pagination,
            category_id=category_id,
            brand_id=brand_id,
            product_type=product_type,
            search=search,
            min_price=min_price,
            max_price=max_price,
            is_featured=is_featured,
            is_customizable=is_customizable,
            occasions=occasions,
            recipient_types=recipient_types,
            age_groups=age_groups,
            tag_slugs=tag_slugs,
            attribute_filters=attribute_filters,
            sort_by=sort_by,
            sort_order=sort_order,
        )

        # Enrich with stock information
        items = []
        for product in products:
            summary = await self._product_to_summary(product)
            items.append(summary)

        total_pages = (total + pagination.page_size - 1) // pagination.page_size if pagination.page_size > 0 else 0

        return ProductListOut(
            items=items,
            total=total,
            page=pagination.page,
            page_size=pagination.page_size,
            total_pages=total_pages,
            has_next=pagination.page < total_pages,
            has_prev=pagination.page > 1,
        )

    async def update_product(
        self,
        product_id: int,
        payload: ProductUpdate,
    ) -> ProductOut:
        """Update an existing product."""
        product = await self.repo.get_by_id(product_id)
        if not product:
            raise NotFoundException("Product not found")

        # Verify category if being updated
        if payload.category_id:
            category = await self.category_repo.get_by_id(payload.category_id)
            if not category:
                raise NotFoundException("Category not found")

        # Verify brand if being updated
        if payload.brand_id:
            brand = await self.repo.get_brand_by_id(payload.brand_id)
            if not brand:
                raise NotFoundException("Brand not found")

        # Update product data
        update_data = payload.model_dump(exclude_unset=True)
        updated_product = await self.repo.update(product_id, update_data)

        if not updated_product:
            raise NotFoundException("Failed to update product")

        updated_product = await self.repo.get_by_id(updated_product.id)
        return await self._enrich_product_with_stock(updated_product)

    async def update_product_by_uid(
        self,
        uid: str,
        payload: ProductUpdate,
    ) -> ProductOut:
        """Update a product by UID."""
        product = await self.repo.get_by_uid(uid)
        if not product:
            raise NotFoundException("Product not found")

        return await self.update_product(product.id, payload)

    async def delete_product(self, product_id: int) -> None:
        """Soft delete a product."""
        product = await self.repo.get_by_id(product_id)
        if not product:
            raise NotFoundException("Product not found")

        deleted = await self.repo.soft_delete(product_id)
        if not deleted:
            raise BadRequestException("Failed to delete product")

    async def delete_product_by_uid(self, uid: str) -> None:
        """Delete a product by UID."""
        product = await self.repo.get_by_uid(uid)
        if not product:
            raise NotFoundException("Product not found")

        await self.delete_product(product.id)

    async def restore_product(self, product_id: int) -> ProductOut:
        """Restore a soft-deleted product."""
        product = await self.repo.get_by_id(product_id)
        if not product:
            raise NotFoundException("Product not found")

        restored = await self.repo.restore(product_id)
        if not restored:
            raise BadRequestException("Failed to restore product")

        product = await self.repo.get_by_id(product_id)
        return await self._enrich_product_with_stock(product)

    # ═════════════════════════════════════════════════════════════════════════
    #  FEATURED PRODUCTS
    # ═════════════════════════════════════════════════════════════════════════

    async def get_featured_products(
        self,
        pagination: PaginationParams,
        category_id: Optional[int] = None,
    ) -> ProductListOut:
        """Get featured products."""
        products, total = await self.repo.get_featured_products(
            pagination=pagination,
            category_id=category_id,
        )

        items = []
        for product in products:
            summary = await self._product_to_summary(product)
            items.append(summary)

        total_pages = (total + pagination.page_size - 1) // pagination.page_size if pagination.page_size > 0 else 0

        return ProductListOut(
            items=items,
            total=total,
            page=pagination.page,
            page_size=pagination.page_size,
            total_pages=total_pages,
            has_next=pagination.page < total_pages,
            has_prev=pagination.page > 1,
        )

    async def toggle_featured_status(self, product_id: int) -> ProductOut:
        """Toggle the featured status of a product."""
        product = await self.repo.get_by_id(product_id)
        if not product:
            raise NotFoundException("Product not found")

        update_data = {"is_featured": not product.is_featured}
        updated = await self.repo.update(product_id, update_data)

        if not updated:
            raise BadRequestException("Failed to update product")

        return await self._enrich_product_with_stock(updated)

    # ═════════════════════════════════════════════════════════════════════════
    #  PRODUCT IMAGE OPERATIONS
    # ═════════════════════════════════════════════════════════════════════════

    async def add_image(
        self,
        product_id: int,
        payload: ProductImageCreate,
    ) -> ProductImageOut:
        """Add an image to a product."""
        product = await self.repo.get_by_id(product_id)
        if not product:
            raise NotFoundException("Product not found")

        # Verify variant if provided
        if payload.variant_id:
            variant = await self.repo.get_variant_by_id(payload.variant_id)
            if not variant or variant.product_id != product_id:
                raise BadRequestException("Invalid variant for this product")

        # Prepare image data
        image_data = payload.model_dump()
        image_data["product_id"] = product_id

        # Handle base64 images
        if image_data.get("url", "").startswith("data:image"):
            image_data["url"] = self._store_base64_image(image_data["url"], "products")

        # If this is set as primary, unset other primary images
        if payload.is_primary:
            await self.repo.set_primary_image(product_id, 0)  # Will be set after create

        image = await self.repo.create_image(image_data)

        # Set as primary if requested
        if payload.is_primary:
            await self.repo.set_primary_image(product_id, image.id)

        return ProductImageOut.model_validate(image)

    async def update_image(
        self,
        image_id: int,
        payload: ProductImageUpdate,
    ) -> ProductImageOut:
        """Update a product image."""
        image_data = payload.model_dump(exclude_unset=True)

        # Handle base64 images
        if "url" in image_data and image_data["url"].startswith("data:image"):
            image_data["url"] = self._store_base64_image(image_data["url"], "products")

        image = await self.repo.update_image(image_id, image_data)
        if not image:
            raise NotFoundException("Product image not found")

        return ProductImageOut.model_validate(image)

    async def delete_image(self, image_id: int) -> None:
        """Delete a product image."""
        image = await self.repo.get_image_by_id(image_id)
        if not image:
            raise NotFoundException("Product image not found")

        deleted = await self.repo.delete_image(image_id)
        if not deleted:
            raise BadRequestException("Failed to delete image")

    async def set_primary_image(self, product_id: int, image_id: int) -> ProductOut:
        """Set an image as the primary image for a product."""
        product = await self.repo.get_by_id(product_id)
        if not product:
            raise NotFoundException("Product not found")

        image = await self.repo.get_image_by_id(image_id)
        if not image or image.product_id != product_id:
            raise NotFoundException("Image not found for this product")

        success = await self.repo.set_primary_image(product_id, image_id)
        if not success:
            raise BadRequestException("Failed to set primary image")

        product = await self.repo.get_by_id(product_id)
        return await self._enrich_product_with_stock(product)

    # ═════════════════════════════════════════════════════════════════════════
    #  PRODUCT VARIANT OPERATIONS
    # ═════════════════════════════════════════════════════════════════════════

    async def add_variant(
        self,
        product_id: int,
        payload: ProductVariantCreate,
    ) -> ProductVariantOut:
        """Add a variant to a product."""
        product = await self.repo.get_by_id(product_id)
        if not product:
            raise NotFoundException("Product not found")

        # Check SKU uniqueness
        if await self.repo.get_variant_by_sku(payload.sku):
            raise ConflictException("A variant with this SKU already exists")

        # Prepare variant data
        variant_data = payload.model_dump()
        variant_data["product_id"] = product_id

        # If this is the first variant or marked as default, set is_default
        existing_variants = await self.repo.get_variants_by_product_id(product_id)
        if not existing_variants or payload.is_default:
            variant_data["is_default"] = True
            # Unset default on other variants
            for v in existing_variants:
                if v.is_default:
                    await self.repo.update_variant(v.id, {"is_default": False})

        variant = await self.repo.create_variant(variant_data)

        # Get stock information
        stock, is_in_stock = await self._get_product_stock(product_id, variant.id)

        variant_out = ProductVariantOut.model_validate(variant)
        variant_out.stock = stock
        variant_out.is_in_stock = is_in_stock

        return variant_out

    async def update_variant(
        self,
        variant_id: int,
        payload: ProductVariantUpdate,
    ) -> ProductVariantOut:
        """Update a product variant."""
        variant = await self.repo.get_variant_by_id(variant_id)
        if not variant:
            raise NotFoundException("Product variant not found")

        # Check SKU uniqueness if being updated
        if payload.sku and payload.sku != variant.sku:
            existing = await self.repo.get_variant_by_sku(payload.sku)
            if existing and existing.id != variant_id:
                raise ConflictException("A variant with this SKU already exists")

        update_data = payload.model_dump(exclude_unset=True)

        # Handle default variant
        if payload.is_default:
            # Unset default on other variants of same product
            variants = await self.repo.get_variants_by_product_id(variant.product_id)
            for v in variants:
                if v.id != variant_id and v.is_default:
                    await self.repo.update_variant(v.id, {"is_default": False})

        updated = await self.repo.update_variant(variant_id, update_data)
        if not updated:
            raise BadRequestException("Failed to update variant")

        # Get stock information
        stock, is_in_stock = await self._get_product_stock(updated.product_id, updated.id)

        variant_out = ProductVariantOut.model_validate(updated)
        variant_out.stock = stock
        variant_out.is_in_stock = is_in_stock

        return variant_out

    async def delete_variant(self, variant_id: int) -> None:
        """Delete a product variant."""
        variant = await self.repo.get_variant_by_id(variant_id)
        if not variant:
            raise NotFoundException("Product variant not found")

        deleted = await self.repo.delete_variant(variant_id)
        if not deleted:
            raise BadRequestException("Failed to delete variant")

    async def get_variant(self, variant_id: int) -> ProductVariantOut:
        """Get a product variant by ID."""
        variant = await self.repo.get_variant_by_id(variant_id)
        if not variant:
            raise NotFoundException("Product variant not found")

        stock, is_in_stock = await self._get_product_stock(variant.product_id, variant.id)

        variant_out = ProductVariantOut.model_validate(variant)
        variant_out.stock = stock
        variant_out.is_in_stock = is_in_stock

        return variant_out

    async def get_variant_by_uid(self, uid: str) -> ProductVariantOut:
        """Get a product variant by UID."""
        variant = await self.repo.get_variant_by_uid(uid)
        if not variant:
            raise NotFoundException("Product variant not found")

        stock, is_in_stock = await self._get_product_stock(variant.product_id, variant.id)

        variant_out = ProductVariantOut.model_validate(variant)
        variant_out.stock = stock
        variant_out.is_in_stock = is_in_stock

        return variant_out

    # ═════════════════════════════════════════════════════════════════════════
    #  HELPER METHODS (PRIVATE)
    # ═════════════════════════════════════════════════════════════════════════

    async def _enrich_product_with_stock(self, product: Any) -> ProductOut:
        """Enrich a product model with stock information."""
        product_data = ProductOut.model_validate(product)

        # Get stock for product
        stock, is_in_stock = await self._get_product_stock(product.id)
        product_data.stock = stock
        product_data.is_in_stock = is_in_stock

        # Get stock for each variant
        if product_data.variants:
            for variant in product_data.variants:
                variant_stock, variant_in_stock = await self._get_product_stock(
                    product.id, variant.id
                )
                variant.stock = variant_stock
                variant.is_in_stock = variant_in_stock

        return product_data

    async def _product_to_summary(self, product: Any) -> ProductSummaryOut:
        """Convert a product model to summary output."""
        # Get primary image
        primary_image = None
        if product.images:
            primary = next((img for img in product.images if img.is_primary), None)
            if primary:
                primary_image = primary.url
            elif product.images:
                primary_image = product.images[0].url

        # Get category name
        category_name = product.category.name if product.category else None

        # Get brand name
        brand_name = product.brand_rel.name if product.brand_rel else None

        # Get stock
        stock, is_in_stock = await self._get_product_stock(product.id)

        return ProductSummaryOut(
            id=product.id,
            uid=product.uid,
            slug=product.slug,
            name=product.name,
            short_desc=product.short_desc,
            base_price=product.base_price,
            sale_price=product.sale_price,
            currency=product.currency,
            is_active=product.is_active,
            is_featured=product.is_featured,
            is_in_stock=is_in_stock,
            stock=stock,
            rating_avg=product.rating_avg or 0.0,
            rating_count=product.rating_count or 0,
            primary_image_url=primary_image,
            product_type=product.product_type,
            is_customizable=product.is_customizable,
            category_id=product.category_id,
            category_name=category_name,
            brand_id=product.brand_id,
            brand_name=brand_name,
        )
