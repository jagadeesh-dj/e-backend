from __future__ import annotations
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional
from core.exceptions import NotFoundException, ConflictException
from utils.pagination import PaginationParams
from modules.categories.repository import CategoryRepository
from modules.categories.schemas import CategoryCreate, CategoryUpdate, CategoryOut, CategoryListOut

class CategoryService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.repo = CategoryRepository(db)

    async def create_category(self, payload: CategoryCreate) -> CategoryOut:
        if payload.parent_id:
            parent = await self.repo.get_by_id(payload.parent_id)
            if not parent:
                raise NotFoundException("Parent category not found")
        data = payload.model_dump()
        category = await self.repo.create(data)
        return CategoryOut.model_validate(category)

    async def get_category(self, category_id: int) -> CategoryOut:
        category = await self.repo.get_by_id(category_id)
        if not category:
            raise NotFoundException("Category not found")
        return CategoryOut.model_validate(category)

    async def get_category_by_uid(self, uid: str) -> CategoryOut:
        category = await self.repo.get_by_uid(uid)
        if not category:
            raise NotFoundException("Category not found")
        return CategoryOut.model_validate(category)

    async def list_categories(self, pagination: PaginationParams,
                               parent_id: Optional[int] = None,
                               is_active: Optional[bool] = True) -> CategoryListOut:
        items, total = await self.repo.get_list(pagination, parent_id, is_active)
        total_pages = (total + pagination.page_size - 1) // pagination.page_size
        return CategoryListOut(
            items=[CategoryOut.model_validate(c) for c in items],
            total=total, page=pagination.page, page_size=pagination.page_size,
            total_pages=total_pages, has_next=pagination.page < total_pages,
            has_prev=pagination.page > 1,
        )

    async def get_tree(self) -> list[CategoryOut]:
        categories = await self.repo.get_all_active()
        return [CategoryOut.model_validate(c) for c in categories if c.parent_id is None]

    async def update_category(self, category_id: int, payload: CategoryUpdate) -> CategoryOut:
        category = await self.repo.get_by_id(category_id)
        if not category:
            raise NotFoundException("Category not found")
        updated = await self.repo.update(category_id, payload.model_dump(exclude_unset=True))
        return CategoryOut.model_validate(updated)

    async def delete_category(self, category_id: int) -> None:
        category = await self.repo.get_by_id(category_id)
        if not category:
            raise NotFoundException("Category not found")
        await self.repo.soft_delete(category_id)
