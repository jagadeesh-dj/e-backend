from __future__ import annotations
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, delete
from sqlalchemy.orm import selectinload
from typing import Optional, List
from modules.categories.models import Category
from utils.pagination import PaginationParams
from slugify import slugify

class CategoryRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_by_id(self, category_id: int) -> Category | None:
        stmt = (
            select(Category)
            .options(selectinload(Category.children))
            .where(Category.id == category_id, Category.deleted_at.is_(None))
        )
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_by_uid(self, uid: str) -> Category | None:
        stmt = select(Category).where(Category.uid == uid, Category.deleted_at.is_(None))
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_by_slug(self, slug: str) -> Category | None:
        stmt = select(Category).where(Category.slug == slug, Category.deleted_at.is_(None))
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_list(self, pagination: PaginationParams, parent_id: Optional[int] = None,
                       is_active: Optional[bool] = True) -> tuple[List[Category], int]:
        conditions = [Category.deleted_at.is_(None)]
        if is_active is not None:
            conditions.append(Category.is_active == is_active)
        if parent_id is not None:
            conditions.append(Category.parent_id == parent_id)
        else:
            conditions.append(Category.parent_id.is_(None))

        stmt = (
            select(Category)
            .options(selectinload(Category.children))
            .where(*conditions)
            .order_by(Category.sort_order.asc(), Category.name.asc())
        )
        total = (await self.db.execute(select(func.count()).select_from(stmt.subquery()))).scalar() or 0
        stmt = stmt.offset(pagination.offset).limit(pagination.page_size)
        result = await self.db.execute(stmt)
        return list(result.scalars().all()), total

    async def get_all_active(self) -> List[Category]:
        stmt = (
            select(Category)
            .options(selectinload(Category.children))
            .where(Category.is_active == True, Category.deleted_at.is_(None))
            .order_by(Category.sort_order.asc())
        )
        result = await self.db.execute(stmt)
        return list(result.scalars().all())

    async def create(self, data: dict) -> Category:
        data["slug"] = slugify(data["name"])
        category = Category(**data)
        self.db.add(category)
        await self.db.flush()
        await self.db.refresh(category)
        return category

    async def update(self, category_id: int, data: dict) -> Category | None:
        category = await self.get_by_id(category_id)
        if not category:
            return None
        if "name" in data and data["name"]:
            data["slug"] = slugify(data["name"])
        for key, value in data.items():
            if value is not None:
                setattr(category, key, value)
        await self.db.flush()
        await self.db.refresh(category)
        return category

    async def soft_delete(self, category_id: int) -> bool:
        category = await self.get_by_id(category_id)
        if not category:
            return False
        from sqlalchemy import func
        category.deleted_at = func.now()
        await self.db.flush()
        return True
