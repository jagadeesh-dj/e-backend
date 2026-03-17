from sqlalchemy.ext.asyncio import AsyncSession
from modules.products.repository import ProductRepository
from modules.products.schemas import (
    ProductCreate,
    ProductImageCreate,
    ProductImageOut,
    ProductOut,
    ProductListOut,
    ProductVariantCreate,
    ProductVariantOut,
)
from utils.pagination import PaginationParams
from core.exceptions import BadRequestException, NotFoundException
import uuid
from slugify import slugify
import base64
from pathlib import Path
from core.config import settings
from modules.inventory.repository import InventoryRepository


class ProductService:
    def __init__(self, db: AsyncSession):
        self.repo = ProductRepository(db)
        self.inventory_repo = InventoryRepository(db)

    async def _get_product_stock(self, product_id: int, variant_id: int = None) -> tuple[int, bool]:
        """Get stock quantity and in_stock status for a product or variant"""
        available = await self.inventory_repo.get_available_qty(product_id, variant_id)
        return available, available > 0

    def _store_base64_image(self, image_base64: str, subdir: str) -> str:
        """Store a base64/data-uri image under uploads/ and return a public URL path."""
        data = image_base64.strip()
        if "," in data:
            # Handle `data:image/...;base64,<payload>`
            data = data.split(",", 1)[1]

        try:
            image_bytes = base64.b64decode(data)
        except Exception as e:
            raise BadRequestException("Invalid base64 image") from e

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

    async def list_products(
        self,
        pagination: PaginationParams,
        category_id: int | None = None,
        search: str | None = None,
        min_price: float | None = None,
        max_price: float | None = None,
        sort_by: str = "created_at",
        sort_order: str = "desc",
        include_inactive: bool = False,
    ) -> ProductListOut:
        items, total = await self.repo.get_list(
            pagination,
            category_id,
            search,
            min_price,
            max_price,
            sort_by,
            sort_order,
            include_inactive=include_inactive,
        )

        # Add stock information to each product
        products_with_stock = []
        for product in items:
            stock, is_in_stock = await self._get_product_stock(product.id)
            product_data = ProductOut.model_validate(product)
            product_data.stock = stock
            product_data.is_in_stock = is_in_stock
            products_with_stock.append(product_data)

        return ProductListOut(
            items=products_with_stock,
            total=total,
            page=pagination.page,
            page_size=pagination.page_size,
            total_pages=(total + pagination.page_size - 1) // pagination.page_size,
            has_next=pagination.page < (total + pagination.page_size - 1) // pagination.page_size,
            has_prev=pagination.page > 1,
        )

    async def get_by_slug(self, slug: str) -> ProductOut:
        product = await self.repo.get_by_slug(slug)
        if not product:
            raise NotFoundException("Product not found")
        
        # Get stock information for product
        stock, is_in_stock = await self._get_product_stock(product.id)
        product_data = ProductOut.model_validate(product)
        product_data.stock = stock
        product_data.is_in_stock = is_in_stock
        
        # Get stock information for each variant
        if product_data.variants:
            for variant in product_data.variants:
                variant_stock, variant_in_stock = await self._get_product_stock(product.id, variant.id)
                variant.stock = variant_stock
                variant.is_in_stock = variant_in_stock
        
        return product_data

    async def get_by_id(self, product_id: int) -> ProductOut:
        product = await self.repo.get_by_id_with_relations(product_id)
        if not product or product.deleted_at is not None or not product.is_active:
            raise NotFoundException("Product not found")
        
        # Get stock information for product
        stock, is_in_stock = await self._get_product_stock(product.id)
        product_data = ProductOut.model_validate(product)
        product_data.stock = stock
        product_data.is_in_stock = is_in_stock
        
        # Get stock information for each variant
        if product_data.variants:
            for variant in product_data.variants:
                variant_stock, variant_in_stock = await self._get_product_stock(product.id, variant.id)
                variant.stock = variant_stock
                variant.is_in_stock = variant_in_stock
        
        return product_data

    async def create_product(self, payload: ProductCreate) -> ProductOut:
        # Generate slug from product name
        slug = slugify(payload.name)
        # Ensure slug is unique
        original_slug = slug
        counter = 1
        while await self.repo.get_by_slug_opts(slug, include_inactive=True, include_deleted=True):
            slug = f"{original_slug}-{counter}"
            counter += 1

        product_data = payload.dict()
        product_data["uid"] = str(uuid.uuid4())
        product_data["slug"] = slug

        product = await self.repo.create(product_data)
        # Avoid async lazy-load during Pydantic validation by eager-loading relations.
        hydrated = await self.repo.get_by_id_with_relations(product.id)
        if not hydrated:
            raise NotFoundException("Product not found")
        
        # Get stock information
        stock, is_in_stock = await self._get_product_stock(hydrated.id)
        product_out = ProductOut.model_validate(hydrated)
        product_out.stock = stock
        product_out.is_in_stock = is_in_stock
        return product_out

    async def update_product(self, product_id: int, payload: ProductCreate) -> ProductOut:
        product_data = payload.dict(exclude_unset=True)
        product = await self.repo.update(product_id, product_data)
        if not product:
            raise NotFoundException("Product not found")
        hydrated = await self.repo.get_by_id_with_relations(product_id)
        if not hydrated:
            raise NotFoundException("Product not found")
        
        # Get stock information
        stock, is_in_stock = await self._get_product_stock(hydrated.id)
        product_out = ProductOut.model_validate(hydrated)
        product_out.stock = stock
        product_out.is_in_stock = is_in_stock
        return product_out

    async def soft_delete(self, product_id: int) -> None:
        product = await self.repo.get_by_id(product_id)
        if not product:
            raise NotFoundException("Product not found")
        await self.repo.soft_delete(product_id)

    async def add_image(self, product_id: int, payload: ProductImageCreate) -> ProductImageOut:
        product = await self.repo.get_by_id(product_id)
        if not product:
            raise NotFoundException("Product not found")

        if payload.variant_id is not None:
            variant = await self.repo.get_variant_by_id(payload.variant_id)
            if not variant or variant.product_id != product_id:
                raise BadRequestException("Invalid variant for this product")

        url = payload.url
        if url.strip().startswith("data:image") or "base64," in url:
            url = self._store_base64_image(url, subdir="products")

        image_data = payload.model_dump()
        image_data["product_id"] = product_id
        image_data["url"] = url

        image = await self.repo.add_image(image_data)
        return ProductImageOut.model_validate(image)

    async def delete_image(self, image_id: int) -> None:
        deleted = await self.repo.delete_image(image_id)
        if not deleted:
            raise NotFoundException("Product image not found")

    async def add_variant(self, product_id: int, payload: ProductVariantCreate) -> ProductVariantOut:
        product = await self.repo.get_by_id(product_id)
        if not product:
            raise NotFoundException("Product not found")

        variant_data = payload.model_dump()
        variant_data["product_id"] = product_id
        variant = await self.repo.add_variant(variant_data)
        
        # Get stock information for variant
        stock, is_in_stock = await self._get_product_stock(product_id, variant.id)
        variant_out = ProductVariantOut.model_validate(variant)
        variant_out.stock = stock
        variant_out.is_in_stock = is_in_stock
        return variant_out

    async def delete_variant(self, variant_id: int) -> None:
        deleted = await self.repo.delete_variant(variant_id)
        if not deleted:
            raise NotFoundException("Product variant not found")
