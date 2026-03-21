from __future__ import annotations
from fastapi import APIRouter, Depends, Path, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional
from db.session import get_db
from dependencies import get_current_admin
from core.responses import success_response, created_response, deleted_response, paginated_response
from utils.pagination import PaginationParams, PaginationParamsDep
from modules.categories.service import CategoryService
from modules.categories.schemas import CategoryCreate, CategoryUpdate

admin_router = APIRouter(prefix="/admin/categories", tags=["Admin – Categories"],
                          dependencies=[Depends(get_current_admin)])
user_router = APIRouter(prefix="/categories", tags=["Categories"])

@admin_router.post("/", status_code=201)
async def create_category(payload: CategoryCreate, db: AsyncSession = Depends(get_db)):
    service = CategoryService(db)
    cat = await service.create_category(payload)
    return created_response(data=cat.model_dump(mode="json"), message="Category created")

@admin_router.get("/")
async def list_categories(
    pagination: PaginationParams = Depends(PaginationParamsDep),
    parent_id: Optional[int] = Query(None),
    is_active: Optional[bool] = Query(None),
    db: AsyncSession = Depends(get_db),
):
    service = CategoryService(db)
    result = await service.list_categories(pagination, parent_id, is_active)
    return paginated_response(items=[c.model_dump(mode="json") for c in result.items],
                               page=result.page, page_size=result.page_size,
                               total=result.total, message="Categories retrieved")

@admin_router.get("/{category_id}")
async def get_category(category_id: int = Path(..., gt=0), db: AsyncSession = Depends(get_db)):
    service = CategoryService(db)
    cat = await service.get_category(category_id)
    return success_response(data=cat.model_dump(mode="json"))

@admin_router.put("/{category_id}")
async def update_category(category_id: int = Path(..., gt=0), payload: CategoryUpdate = ...,
                           db: AsyncSession = Depends(get_db)):
    service = CategoryService(db)
    cat = await service.update_category(category_id, payload)
    return success_response(data=cat.model_dump(mode="json"), message="Category updated")

@admin_router.delete("/{category_id}")
async def delete_category(category_id: int = Path(..., gt=0), db: AsyncSession = Depends(get_db)):
    service = CategoryService(db)
    await service.delete_category(category_id)
    return deleted_response(message="Category deleted")

@user_router.get("/")
async def public_list_categories(db: AsyncSession = Depends(get_db)):
    service = CategoryService(db)
    tree = await service.get_tree()
    return success_response(data=[c.model_dump(mode="json") for c in tree])

@user_router.get("/{category_id}")
async def public_get_category(category_id: int = Path(..., gt=0), db: AsyncSession = Depends(get_db)):
    service = CategoryService(db)
    cat = await service.get_category(category_id)
    return success_response(data=cat.model_dump(mode="json"))

router = APIRouter()
router.include_router(admin_router)
router.include_router(user_router)
