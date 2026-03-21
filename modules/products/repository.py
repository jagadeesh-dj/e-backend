"""Data access layer for products module.

Production-grade repository with comprehensive queries for:
- Product: Core product entity with all metadata
- ProductVariant: Variant options
- ProductImage: Product images
- ProductAttribute: Attributes and specifications
- ProductTag: Product tags
- Brand: Brand information
- ProductDeliveryOption: Delivery options
- ProductBundle: Bundle products
- RelatedProduct: Product relations
"""

from __future__ import annotations

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, delete, func, or_, and_, distinct
from sqlalchemy.orm import selectinload, joinedload, contains_eager
from sqlalchemy.sql import Select
from typing import Optional, List, Dict, Any

from modules.products.models import (
    Product,
    ProductVariant,
    ProductImage,
    ProductAttribute,
    ProductAttributeValue,
    ProductAttributeAssignment,
    ProductTag,
    ProductTagAssignment,
    Brand,
    ProductDeliveryOption,
    ProductBundleItem,
    RelatedProduct,
    ProductType,
)
from utils.pagination import PaginationParams


class ProductRepository:
    """Repository for product data access."""

    def __init__(self, db: AsyncSession):
        self.db = db

    # ═════════════════════════════════════════════════════════════════════════
    #  PRODUCT QUERIES
    # ═════════════════════════════════════════════════════════════════════════

    def _get_product_query_with_relations(self) -> Select:
        """Build base query with eager-loaded relations."""
        return (
            select(Product)
            .options(
                selectinload(Product.images),
                selectinload(Product.variants),
                selectinload(Product.attribute_assignments),
                selectinload(Product.tag_assignments).selectinload(ProductTagAssignment.tag),
                selectinload(Product.delivery_options),
                selectinload(Product.bundle_items),
                selectinload(Product.related_from),
                selectinload(Product.brand_rel),
                selectinload(Product.category),
            )
        )

    async def get_by_id(self, product_id: int) -> Product | None:
        """Get product by ID with relations."""
        stmt = self._get_product_query_with_relations().where(
            Product.id == product_id,
            Product.deleted_at.is_(None)
        )
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_by_uid(self, uid: str) -> Product | None:
        """Get product by UID with relations."""
        stmt = self._get_product_query_with_relations().where(
            Product.uid == uid,
            Product.deleted_at.is_(None)
        )
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_by_slug(self, slug: str) -> Product | None:
        """Get product by slug with relations."""
        stmt = self._get_product_query_with_relations().where(
            Product.slug == slug,
            Product.deleted_at.is_(None)
        )
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_by_sku(self, sku: str) -> Product | None:
        """Get product by SKU."""
        stmt = select(Product).where(
            Product.sku == sku,
            Product.deleted_at.is_(None)
        )
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_by_slug_opts(
        self,
        slug: str,
        *,
        include_inactive: bool = True,
        include_deleted: bool = False,
    ) -> Product | None:
        """Get product by slug with options for inactive/deleted."""
        conditions = [Product.slug == slug]
        if not include_inactive:
            conditions.append(Product.is_active == True)
        if not include_deleted:
            conditions.append(Product.deleted_at.is_(None))

        stmt = (
            self._get_product_query_with_relations()
            .where(*conditions)
        )
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_list(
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
        is_active: Optional[bool] = True,
        occasions: Optional[List[str]] = None,
        recipient_types: Optional[List[str]] = None,
        age_groups: Optional[List[str]] = None,
        tag_slugs: Optional[List[str]] = None,
        attribute_filters: Optional[Dict[str, List[str]]] = None,
        sort_by: str = "created_at",
        sort_order: str = "desc",
    ) -> tuple[List[Product], int]:
        """Get paginated list of products with comprehensive filters."""
        # Build base query
        stmt = select(Product).where(Product.deleted_at.is_(None))

        # Apply filters
        conditions = []

        if is_active is not None:
            conditions.append(Product.is_active == is_active)

        if category_id:
            conditions.append(Product.category_id == category_id)

        if brand_id:
            conditions.append(Product.brand_id == brand_id)

        if product_type:
            conditions.append(Product.product_type == product_type)

        if search:
            conditions.append(
                or_(
                    Product.name.ilike(f"%{search}%"),
                    Product.short_desc.ilike(f"%{search}%"),
                    Product.description.ilike(f"%{search}%"),
                )
            )

        if min_price is not None:
            conditions.append(Product.base_price >= min_price)

        if max_price is not None:
            conditions.append(Product.base_price <= max_price)

        if is_featured is not None:
            conditions.append(Product.is_featured == is_featured)

        if is_customizable is not None:
            conditions.append(Product.is_customizable == is_customizable)

        # JSON array filters (for occasions, recipient_types, age_groups)
        if occasions:
            for occasion in occasions:
                conditions.append(Product.occasions.contains([occasion]))

        if recipient_types:
            for recipient_type in recipient_types:
                conditions.append(Product.recipient_types.contains([recipient_type]))

        if age_groups:
            for age_group in age_groups:
                conditions.append(Product.age_groups.contains([age_group]))

        if conditions:
            stmt = stmt.where(and_(*conditions))

        # Tag filter
        if tag_slugs:
            tag_subquery = (
                select(ProductTagAssignment.product_id)
                .join(ProductTag)
                .where(ProductTag.slug.in_(tag_slugs))
            )
            stmt = stmt.where(Product.id.in_(tag_subquery))

        # Attribute filter
        if attribute_filters:
            for attr_code, attr_values in attribute_filters.items():
                attr_subquery = (
                    select(ProductAttributeAssignment.product_id)
                    .join(ProductAttribute)
                    .join(ProductAttributeValue)
                    .where(
                        ProductAttribute.code == attr_code,
                        ProductAttributeValue.slug.in_(attr_values)
                    )
                )
                stmt = stmt.where(Product.id.in_(attr_subquery))

        # Apply sorting
        sort_column = getattr(Product, sort_by, Product.created_at)
        if sort_order == "desc":
            stmt = stmt.order_by(sort_column.desc())
        else:
            stmt = stmt.order_by(sort_column.asc())

        # Get total count
        total_stmt = select(func.count()).select_from(stmt.subquery())
        total_result = await self.db.execute(total_stmt)
        total = total_result.scalar() or 0

        # Apply pagination
        stmt = stmt.offset(pagination.offset).limit(pagination.page_size)
        result = await self.db.execute(stmt)
        products = list(result.scalars().all())

        return products, total

    async def get_featured_products(
        self,
        pagination: PaginationParams,
        category_id: Optional[int] = None,
    ) -> tuple[List[Product], int]:
        """Get featured products."""
        conditions = [
            Product.is_featured == True,
            Product.is_active == True,
            Product.deleted_at.is_(None),
        ]
        if category_id:
            conditions.append(Product.category_id == category_id)

        stmt = (
            self._get_product_query_with_relations()
            .where(*conditions)
            .order_by(Product.sort_order.asc(), Product.created_at.desc())
        )

        total_stmt = select(func.count()).select_from(stmt.subquery())
        total_result = await self.db.execute(total_stmt)
        total = total_result.scalar() or 0

        stmt = stmt.offset(pagination.offset).limit(pagination.page_size)
        result = await self.db.execute(stmt)
        products = list(result.scalars().all())

        return products, total

    async def get_products_by_category(
        self,
        category_id: int,
        pagination: PaginationParams,
        include_inactive: bool = False,
    ) -> tuple[List[Product], int]:
        """Get products by category."""
        conditions = [
            Product.category_id == category_id,
            Product.deleted_at.is_(None),
        ]
        if not include_inactive:
            conditions.append(Product.is_active == True)

        stmt = (
            self._get_product_query_with_relations()
            .where(*conditions)
            .order_by(Product.created_at.desc())
        )

        total_stmt = select(func.count()).select_from(stmt.subquery())
        total_result = await self.db.execute(total_stmt)
        total = total_result.scalar() or 0

        stmt = stmt.offset(pagination.offset).limit(pagination.page_size)
        result = await self.db.execute(stmt)
        products = list(result.scalars().all())

        return products, total

    async def get_products_by_brand(
        self,
        brand_id: int,
        pagination: PaginationParams,
    ) -> tuple[List[Product], int]:
        """Get products by brand."""
        conditions = [
            Product.brand_id == brand_id,
            Product.is_active == True,
            Product.deleted_at.is_(None),
        ]

        stmt = (
            self._get_product_query_with_relations()
            .where(*conditions)
            .order_by(Product.created_at.desc())
        )

        total_stmt = select(func.count()).select_from(stmt.subquery())
        total_result = await self.db.execute(total_stmt)
        total = total_result.scalar() or 0

        stmt = stmt.offset(pagination.offset).limit(pagination.page_size)
        result = await self.db.execute(stmt)
        products = list(result.scalars().all())

        return products, total

    async def search_products(
        self,
        search_query: str,
        pagination: PaginationParams,
    ) -> tuple[List[Product], int]:
        """Search products by name, description, or SKU."""
        conditions = [
            Product.deleted_at.is_(None),
            Product.is_active == True,
            or_(
                Product.name.ilike(f"%{search_query}%"),
                Product.short_desc.ilike(f"%{search_query}%"),
                Product.description.ilike(f"%{search_query}%"),
                Product.sku.ilike(f"%{search_query}%"),
            )
        ]

        stmt = (
            self._get_product_query_with_relations()
            .where(*conditions)
            .order_by(Product.created_at.desc())
        )

        total_stmt = select(func.count()).select_from(stmt.subquery())
        total_result = await self.db.execute(total_stmt)
        total = total_result.scalar() or 0

        stmt = stmt.offset(pagination.offset).limit(pagination.page_size)
        result = await self.db.execute(stmt)
        products = list(result.scalars().all())

        return products, total

    async def create(self, product_data: dict) -> Product:
        """Create a new product."""
        product = Product(**product_data)
        self.db.add(product)
        await self.db.flush()
        await self.db.refresh(product)
        return product

    async def update(self, product_id: int, product_data: dict) -> Product | None:
        """Update an existing product."""
        product = await self.get_by_id(product_id)
        if not product:
            return None

        for key, value in product_data.items():
            if value is not None:
                setattr(product, key, value)

        await self.db.flush()
        await self.db.refresh(product)
        return product

    async def soft_delete(self, product_id: int) -> bool:
        """Soft delete a product."""
        product = await self.get_by_id(product_id)
        if not product:
            return False

        product.deleted_at = func.now()
        await self.db.flush()
        return True

    async def hard_delete(self, product_id: int) -> bool:
        """Permanently delete a product."""
        stmt = delete(Product).where(Product.id == product_id)
        result = await self.db.execute(stmt)
        return result.rowcount > 0

    async def restore(self, product_id: int) -> bool:
        """Restore a soft-deleted product."""
        product = await self.get_by_id(product_id)
        if not product or product.deleted_at is None:
            return False

        product.deleted_at = None
        await self.db.flush()
        return True

    async def exists_by_slug(self, slug: str) -> bool:
        """Check if a product with given slug exists."""
        stmt = select(Product.id).where(Product.slug == slug)
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none() is not None

    async def exists_by_sku(self, sku: str) -> bool:
        """Check if a product with given SKU exists."""
        stmt = select(Product.id).where(Product.sku == sku)
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none() is not None

    # ═════════════════════════════════════════════════════════════════════════
    #  PRODUCT IMAGE QUERIES
    # ═════════════════════════════════════════════════════════════════════════

    async def get_image_by_id(self, image_id: int) -> ProductImage | None:
        """Get product image by ID."""
        stmt = select(ProductImage).where(ProductImage.id == image_id)
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_image_by_uid(self, uid: str) -> ProductImage | None:
        """Get product image by UID."""
        stmt = select(ProductImage).where(ProductImage.uid == uid)
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_images_by_product_id(
        self,
        product_id: int,
    ) -> List[ProductImage]:
        """Get all images for a product."""
        stmt = (
            select(ProductImage)
            .where(ProductImage.product_id == product_id)
            .order_by(ProductImage.sort_order.asc())
        )
        result = await self.db.execute(stmt)
        return list(result.scalars().all())

    async def create_image(self, image_data: dict) -> ProductImage:
        """Create a product image."""
        image = ProductImage(**image_data)
        self.db.add(image)
        await self.db.flush()
        await self.db.refresh(image)
        return image

    async def update_image(self, image_id: int, image_data: dict) -> ProductImage | None:
        """Update a product image."""
        image = await self.get_image_by_id(image_id)
        if not image:
            return None

        for key, value in image_data.items():
            if value is not None:
                setattr(image, key, value)

        await self.db.flush()
        await self.db.refresh(image)
        return image

    async def delete_image(self, image_id: int) -> bool:
        """Delete a product image."""
        image = await self.get_image_by_id(image_id)
        if not image:
            return False

        await self.db.delete(image)
        await self.db.flush()
        return True

    async def set_primary_image(self, product_id: int, image_id: int) -> bool:
        """Set an image as the primary image for a product."""
        # First, unset all primary images
        await self.db.execute(
            update(ProductImage)
            .where(ProductImage.product_id == product_id, ProductImage.is_primary == True)
            .values(is_primary=False)
        )

        # Then set the specified image as primary
        image = await self.get_image_by_id(image_id)
        if not image or image.product_id != product_id:
            return False

        image.is_primary = True
        await self.db.flush()
        return True

    # ═════════════════════════════════════════════════════════════════════════
    #  PRODUCT VARIANT QUERIES
    # ═════════════════════════════════════════════════════════════════════════

    async def get_variant_by_id(self, variant_id: int) -> ProductVariant | None:
        """Get product variant by ID."""
        stmt = select(ProductVariant).where(ProductVariant.id == variant_id)
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_variant_by_uid(self, uid: str) -> ProductVariant | None:
        """Get product variant by UID."""
        stmt = select(ProductVariant).where(ProductVariant.uid == uid)
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_variant_by_sku(self, sku: str) -> ProductVariant | None:
        """Get product variant by SKU."""
        stmt = select(ProductVariant).where(ProductVariant.sku == sku)
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_variants_by_product_id(
        self,
        product_id: int,
        active_only: bool = True,
    ) -> List[ProductVariant]:
        """Get all variants for a product."""
        conditions = [ProductVariant.product_id == product_id]
        if active_only:
            conditions.append(ProductVariant.is_active == True)

        stmt = (
            select(ProductVariant)
            .where(*conditions)
            .order_by(ProductVariant.sort_order.asc())
        )
        result = await self.db.execute(stmt)
        return list(result.scalars().all())

    async def create_variant(self, variant_data: dict) -> ProductVariant:
        """Create a product variant."""
        variant = ProductVariant(**variant_data)
        self.db.add(variant)
        await self.db.flush()
        await self.db.refresh(variant)
        return variant

    async def update_variant(self, variant_id: int, variant_data: dict) -> ProductVariant | None:
        """Update a product variant."""
        variant = await self.get_variant_by_id(variant_id)
        if not variant:
            return None

        for key, value in variant_data.items():
            if value is not None:
                setattr(variant, key, value)

        await self.db.flush()
        await self.db.refresh(variant)
        return variant

    async def delete_variant(self, variant_id: int) -> bool:
        """Delete a product variant."""
        variant = await self.get_variant_by_id(variant_id)
        if not variant:
            return False

        await self.db.delete(variant)
        await self.db.flush()
        return True

    async def get_default_variant(self, product_id: int) -> ProductVariant | None:
        """Get the default variant for a product."""
        stmt = select(ProductVariant).where(
            ProductVariant.product_id == product_id,
            ProductVariant.is_default == True,
        )
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    # ═════════════════════════════════════════════════════════════════════════
    #  BRAND QUERIES
    # ═════════════════════════════════════════════════════════════════════════

    async def get_brand_by_id(self, brand_id: int) -> Brand | None:
        """Get brand by ID."""
        stmt = select(Brand).where(Brand.id == brand_id)
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_brand_by_uid(self, uid: str) -> Brand | None:
        """Get brand by UID."""
        stmt = select(Brand).where(Brand.uid == uid)
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_brand_by_slug(self, slug: str) -> Brand | None:
        """Get brand by slug."""
        stmt = select(Brand).where(Brand.slug == slug)
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_brands(
        self,
        pagination: PaginationParams,
        is_active: bool = True,
    ) -> tuple[List[Brand], int]:
        """Get paginated list of brands."""
        conditions = []
        if is_active:
            conditions.append(Brand.is_active == True)

        stmt = (
            select(Brand)
            .where(*conditions)
            .order_by(Brand.sort_order.asc(), Brand.name.asc())
        )

        total_stmt = select(func.count()).select_from(stmt.subquery())
        total_result = await self.db.execute(total_stmt)
        total = total_result.scalar() or 0

        stmt = stmt.offset(pagination.offset).limit(pagination.page_size)
        result = await self.db.execute(stmt)
        brands = list(result.scalars().all())

        return brands, total

    async def create_brand(self, brand_data: dict) -> Brand:
        """Create a brand."""
        brand = Brand(**brand_data)
        self.db.add(brand)
        await self.db.flush()
        await self.db.refresh(brand)
        return brand

    async def update_brand(self, brand_id: int, brand_data: dict) -> Brand | None:
        """Update a brand."""
        brand = await self.get_brand_by_id(brand_id)
        if not brand:
            return None

        for key, value in brand_data.items():
            if value is not None:
                setattr(brand, key, value)

        await self.db.flush()
        await self.db.refresh(brand)
        return brand

    async def delete_brand(self, brand_id: int) -> bool:
        """Delete a brand."""
        brand = await self.get_brand_by_id(brand_id)
        if not brand:
            return False

        await self.db.delete(brand)
        await self.db.flush()
        return True

    # ═════════════════════════════════════════════════════════════════════════
    #  ATTRIBUTE QUERIES
    # ═════════════════════════════════════════════════════════════════════════

    async def get_attribute_by_id(self, attribute_id: int) -> ProductAttribute | None:
        """Get product attribute by ID."""
        stmt = select(ProductAttribute).where(ProductAttribute.id == attribute_id)
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_attribute_by_code(self, code: str) -> ProductAttribute | None:
        """Get product attribute by code."""
        stmt = select(ProductAttribute).where(ProductAttribute.code == code)
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_attributes(
        self,
        is_filterable: Optional[bool] = None,
        is_active: bool = True,
    ) -> List[ProductAttribute]:
        """Get attributes with optional filters."""
        conditions = []
        if is_filterable is not None:
            conditions.append(ProductAttribute.is_filterable == is_filterable)
        if is_active:
            conditions.append(ProductAttribute.is_active == True)

        stmt = (
            select(ProductAttribute)
            .options(selectinload(ProductAttribute.values))
            .where(*conditions)
            .order_by(ProductAttribute.sort_order.asc(), ProductAttribute.name.asc())
        )
        result = await self.db.execute(stmt)
        return list(result.scalars().all())

    async def create_attribute(self, attribute_data: dict) -> ProductAttribute:
        """Create a product attribute."""
        attribute = ProductAttribute(**attribute_data)
        self.db.add(attribute)
        await self.db.flush()
        await self.db.refresh(attribute)
        return attribute

    async def update_attribute(
        self,
        attribute_id: int,
        attribute_data: dict,
    ) -> ProductAttribute | None:
        """Update a product attribute."""
        attribute = await self.get_attribute_by_id(attribute_id)
        if not attribute:
            return None

        for key, value in attribute_data.items():
            if value is not None:
                setattr(attribute, key, value)

        await self.db.flush()
        await self.db.refresh(attribute)
        return attribute

    async def delete_attribute(self, attribute_id: int) -> bool:
        """Delete a product attribute."""
        stmt = delete(ProductAttribute).where(ProductAttribute.id == attribute_id)
        result = await self.db.execute(stmt)
        return result.rowcount > 0

    # ═════════════════════════════════════════════════════════════════════════
    #  ATTRIBUTE VALUE QUERIES
    # ═════════════════════════════════════════════════════════════════════════

    async def get_attribute_value_by_id(self, value_id: int) -> ProductAttributeValue | None:
        """Get attribute value by ID."""
        stmt = select(ProductAttributeValue).where(ProductAttributeValue.id == value_id)
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_attribute_values_by_attribute_id(
        self,
        attribute_id: int,
    ) -> List[ProductAttributeValue]:
        """Get all values for an attribute."""
        stmt = (
            select(ProductAttributeValue)
            .where(ProductAttributeValue.attribute_id == attribute_id)
            .order_by(ProductAttributeValue.sort_order.asc())
        )
        result = await self.db.execute(stmt)
        return list(result.scalars().all())

    async def create_attribute_value(self, value_data: dict) -> ProductAttributeValue:
        """Create an attribute value."""
        value = ProductAttributeValue(**value_data)
        self.db.add(value)
        await self.db.flush()
        await self.db.refresh(value)
        return value

    async def delete_attribute_value(self, value_id: int) -> bool:
        """Delete an attribute value."""
        stmt = delete(ProductAttributeValue).where(ProductAttributeValue.id == value_id)
        result = await self.db.execute(stmt)
        return result.rowcount > 0

    # ═════════════════════════════════════════════════════════════════════════
    #  TAG QUERIES
    # ═════════════════════════════════════════════════════════════════════════

    async def get_tag_by_id(self, tag_id: int) -> ProductTag | None:
        """Get product tag by ID."""
        stmt = select(ProductTag).where(ProductTag.id == tag_id)
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_tag_by_slug(self, slug: str) -> ProductTag | None:
        """Get product tag by slug."""
        stmt = select(ProductTag).where(ProductTag.slug == slug)
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_tags(self, is_active: bool = True) -> List[ProductTag]:
        """Get all tags."""
        conditions = []
        if is_active:
            conditions.append(ProductTag.is_active == True)

        stmt = select(ProductTag).where(*conditions).order_by(ProductTag.name.asc())
        result = await self.db.execute(stmt)
        return list(result.scalars().all())

    async def create_tag(self, tag_data: dict) -> ProductTag:
        """Create a product tag."""
        tag = ProductTag(**tag_data)
        self.db.add(tag)
        await self.db.flush()
        await self.db.refresh(tag)
        return tag

    async def delete_tag(self, tag_id: int) -> bool:
        """Delete a product tag."""
        stmt = delete(ProductTag).where(ProductTag.id == tag_id)
        result = await self.db.execute(stmt)
        return result.rowcount > 0

    # ═════════════════════════════════════════════════════════════════════════
    #  PRODUCT-TAG ASSIGNMENT QUERIES
    # ═════════════════════════════════════════════════════════════════════════

    async def get_product_tags(self, product_id: int) -> List[ProductTagAssignment]:
        """Get all tags assigned to a product."""
        stmt = (
            select(ProductTagAssignment)
            .options(selectinload(ProductTagAssignment.tag))
            .where(ProductTagAssignment.product_id == product_id)
        )
        result = await self.db.execute(stmt)
        return list(result.scalars().all())

    async def assign_tag_to_product(
        self,
        product_id: int,
        tag_id: int,
    ) -> ProductTagAssignment:
        """Assign a tag to a product."""
        assignment = ProductTagAssignment(product_id=product_id, tag_id=tag_id)
        self.db.add(assignment)
        await self.db.flush()
        await self.db.refresh(assignment)
        return assignment

    async def remove_tag_from_product(self, product_id: int, tag_id: int) -> bool:
        """Remove a tag from a product."""
        stmt = delete(ProductTagAssignment).where(
            ProductTagAssignment.product_id == product_id,
            ProductTagAssignment.tag_id == tag_id,
        )
        result = await self.db.execute(stmt)
        return result.rowcount > 0

    # ═════════════════════════════════════════════════════════════════════════
    #  DELIVERY OPTION QUERIES
    # ═════════════════════════════════════════════════════════════════════════

    async def get_delivery_options_by_product_id(
        self,
        product_id: int,
    ) -> List[ProductDeliveryOption]:
        """Get all delivery options for a product."""
        stmt = select(ProductDeliveryOption).where(
            ProductDeliveryOption.product_id == product_id
        )
        result = await self.db.execute(stmt)
        return list(result.scalars().all())

    async def create_delivery_option(
        self,
        option_data: dict,
    ) -> ProductDeliveryOption:
        """Create a delivery option."""
        option = ProductDeliveryOption(**option_data)
        self.db.add(option)
        await self.db.flush()
        await self.db.refresh(option)
        return option

    async def update_delivery_option(
        self,
        option_id: int,
        option_data: dict,
    ) -> ProductDeliveryOption | None:
        """Update a delivery option."""
        stmt = select(ProductDeliveryOption).where(ProductDeliveryOption.id == option_id)
        result = await self.db.execute(stmt)
        option = result.scalar_one_or_none()
        if not option:
            return None

        for key, value in option_data.items():
            if value is not None:
                setattr(option, key, value)

        await self.db.flush()
        await self.db.refresh(option)
        return option

    async def delete_delivery_option(self, option_id: int) -> bool:
        """Delete a delivery option."""
        stmt = delete(ProductDeliveryOption).where(ProductDeliveryOption.id == option_id)
        result = await self.db.execute(stmt)
        return result.rowcount > 0

    # ═════════════════════════════════════════════════════════════════════════
    #  BUNDLE ITEM QUERIES
    # ═════════════════════════════════════════════════════════════════════════

    async def get_bundle_items_by_bundle_id(
        self,
        bundle_id: int,
    ) -> List[ProductBundleItem]:
        """Get all items in a bundle."""
        stmt = select(ProductBundleItem).where(
            ProductBundleItem.bundle_id == bundle_id
        )
        result = await self.db.execute(stmt)
        return list(result.scalars().all())

    async def create_bundle_item(self, item_data: dict) -> ProductBundleItem:
        """Create a bundle item."""
        item = ProductBundleItem(**item_data)
        self.db.add(item)
        await self.db.flush()
        await self.db.refresh(item)
        return item

    async def delete_bundle_item(self, item_id: int) -> bool:
        """Delete a bundle item."""
        stmt = delete(ProductBundleItem).where(ProductBundleItem.id == item_id)
        result = await self.db.execute(stmt)
        return result.rowcount > 0

    # ═════════════════════════════════════════════════════════════════════════
    #  RELATED PRODUCT QUERIES
    # ═════════════════════════════════════════════════════════════════════════

    async def get_related_products(
        self,
        product_id: int,
        relation_type: Optional[str] = None,
        limit: int = 10,
    ) -> List[RelatedProduct]:
        """Get related products for a product."""
        conditions = [RelatedProduct.product_id == product_id]
        if relation_type:
            conditions.append(RelatedProduct.relation_type == relation_type)

        stmt = (
            select(RelatedProduct)
            .where(*conditions)
            .limit(limit)
        )
        result = await self.db.execute(stmt)
        return list(result.scalars().all())

    async def create_related_product(
        self,
        relation_data: dict,
    ) -> RelatedProduct:
        """Create a related product relation."""
        relation = RelatedProduct(**relation_data)
        self.db.add(relation)
        await self.db.flush()
        await self.db.refresh(relation)
        return relation

    async def delete_related_product(self, relation_id: int) -> bool:
        """Delete a related product relation."""
        stmt = delete(RelatedProduct).where(RelatedProduct.id == relation_id)
        result = await self.db.execute(stmt)
        return result.rowcount > 0

    # ═════════════════════════════════════════════════════════════════════════
    #  STATISTICS & ANALYTICS
    # ═════════════════════════════════════════════════════════════════════════

    async def get_product_statistics(self) -> dict:
        """Get overall product statistics."""
        # Total products
        total_stmt = select(func.count(Product.id)).where(Product.deleted_at.is_(None))
        total_result = await self.db.execute(total_stmt)
        total_products = total_result.scalar() or 0

        # Active products
        active_stmt = select(func.count(Product.id)).where(
            Product.is_active == True,
            Product.deleted_at.is_(None)
        )
        active_result = await self.db.execute(active_stmt)
        active_products = active_result.scalar() or 0

        # Featured products
        featured_stmt = select(func.count(Product.id)).where(
            Product.is_featured == True,
            Product.is_active == True,
            Product.deleted_at.is_(None)
        )
        featured_result = await self.db.execute(featured_stmt)
        featured_products = featured_result.scalar() or 0

        # Products by type
        type_stmt = select(
            Product.product_type,
            func.count(Product.id)
        ).where(
            Product.deleted_at.is_(None)
        ).group_by(Product.product_type)
        type_result = await self.db.execute(type_stmt)
        products_by_type = {row[0].value: row[1] for row in type_result.all()}

        return {
            "total_products": total_products,
            "active_products": active_products,
            "featured_products": featured_products,
            "products_by_type": products_by_type,
        }

    async def get_low_stock_products(
        self,
        threshold: int = 10,
        limit: int = 50,
    ) -> List[Product]:
        """Get products with low stock."""
        # This would need inventory integration
        # For now, return a placeholder
        return []

    async def get_out_of_stock_products(
        self,
        limit: int = 50,
    ) -> List[Product]:
        """Get products that are out of stock."""
        # This would need inventory integration
        # For now, return a placeholder
        return []


# Import update for set_primary_image
from sqlalchemy import update
