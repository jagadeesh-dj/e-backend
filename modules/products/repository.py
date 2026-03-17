from sqlalchemy import select, func, or_, and_
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from modules.products.models import Product, ProductImage, ProductVariant
from utils.pagination import PaginationParams


class ProductRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_by_id(self, product_id: int) -> Product | None:
        result = await self.db.execute(
            select(Product).where(Product.id == product_id)
        )
        return result.scalar_one_or_none()

    async def get_by_id_with_relations(self, product_id: int) -> Product | None:
        result = await self.db.execute(
            select(Product)
            .options(
                selectinload(Product.images),
                selectinload(Product.category),
                selectinload(Product.variants),
            )
            .where(Product.id == product_id)
            .execution_options(populate_existing=True)
        )
        return result.scalar_one_or_none()

    async def get_by_slug(self, slug: str) -> Product | None:
        return await self.get_by_slug_opts(slug, include_inactive=False, include_deleted=False)

    async def get_by_slug_opts(
        self,
        slug: str,
        *,
        include_inactive: bool = True,
        include_deleted: bool = True,
    ) -> Product | None:
        conditions = [Product.slug == slug]
        if not include_inactive:
            conditions.append(Product.is_active == True)
        if not include_deleted:
            conditions.append(Product.deleted_at == None)

        result = await self.db.execute(
            select(Product)
            .options(
                selectinload(Product.images),
                selectinload(Product.category),
                selectinload(Product.variants),
            )
            .where(*conditions)
        )
        return result.scalar_one_or_none()

    async def get_list(
        self,
        pagination: PaginationParams,
        category_id: int | None = None,
        search: str | None = None,
        min_price: float | None = None,
        max_price: float | None = None,
        sort_by: str = "created_at",
        sort_order: str = "desc",
        include_inactive: bool = False,
    ):
        query = (
            select(Product)
            .options(
                selectinload(Product.images),
                selectinload(Product.category),
                selectinload(Product.variants),
                # Note: We won't load inventory here for performance reasons
            )
            .where(Product.deleted_at == None)
        )

        if not include_inactive:
            query = query.where(Product.is_active == True)

        if category_id:
            query = query.where(Product.category_id == category_id)
        if search:
            query = query.where(
                or_(
                    Product.name.ilike(f"%{search}%"),
                    Product.brand.ilike(f"%{search}%"),
                )
            )
        if min_price is not None:
            query = query.where(Product.base_price >= min_price)
        if max_price is not None:
            query = query.where(Product.base_price <= max_price)

        sort_col = getattr(Product, sort_by, Product.created_at)
        query = query.order_by(
            sort_col.desc() if sort_order == "desc" else sort_col.asc()
        )

        total_query = select(func.count()).select_from(query.subquery())
        total = (await self.db.execute(total_query)).scalar()

        query = query.offset(pagination.offset).limit(pagination.page_size)
        result = await self.db.execute(query)
        return result.scalars().all(), total

    async def get_by_sku(self, sku: str) -> Product | None:
        result = await self.db.execute(select(Product).where(Product.sku == sku))
        return result.scalar_one_or_none()

    async def create(self, product_data: dict) -> Product:
        product = Product(**product_data)
        self.db.add(product)
        await self.db.flush()
        # Ensure server-side defaults like created_at/updated_at are loaded.
        await self.db.refresh(product)
        return product

    async def update(self, product_id: int, product_data: dict) -> Product:
        result = await self.db.execute(
            select(Product).where(Product.id == product_id)
        )
        product = result.scalar_one_or_none()
        if product:
            for key, value in product_data.items():
                setattr(product, key, value)
            await self.db.flush()
            # Reload updated_at and other server-side values in async-safe way.
            await self.db.refresh(product)
        return product

    async def soft_delete(self, product_id: int) -> None:
        result = await self.db.execute(
            select(Product).where(Product.id == product_id)
        )
        product = result.scalar_one_or_none()
        if product:
            product.deleted_at = func.now()
            await self.db.flush()

    async def get_image_by_id(self, image_id: int) -> ProductImage | None:
        result = await self.db.execute(
            select(ProductImage).where(ProductImage.id == image_id)
        )
        return result.scalar_one_or_none()

    async def add_image(self, image_data: dict) -> ProductImage:
        image = ProductImage(**image_data)
        self.db.add(image)
        await self.db.flush()
        await self.db.refresh(image)
        return image

    async def delete_image(self, image_id: int) -> bool:
        image = await self.get_image_by_id(image_id)
        if not image:
            return False
        await self.db.delete(image)
        await self.db.flush()
        return True

    async def get_variant_by_id(self, variant_id: int) -> ProductVariant | None:
        result = await self.db.execute(
            select(ProductVariant).where(ProductVariant.id == variant_id)
        )
        return result.scalar_one_or_none()

    async def add_variant(self, variant_data: dict) -> ProductVariant:
        variant = ProductVariant(**variant_data)
        self.db.add(variant)
        await self.db.flush()
        await self.db.refresh(variant)
        return variant

    async def delete_variant(self, variant_id: int) -> bool:
        variant = await self.get_variant_by_id(variant_id)
        if not variant:
            return False
        await self.db.delete(variant)
        await self.db.flush()
        return True
