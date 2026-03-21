from __future__ import annotations
from fastapi import APIRouter, Depends, Path, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional
from db.session import get_db
from dependencies import get_current_admin
from core.responses import success_response, created_response, paginated_response
from utils.pagination import PaginationParams, PaginationParamsDep
from modules.inventory.service import InventoryService
from modules.inventory.schemas import InventoryCreate, InventoryUpdate, StockAdjustment

router = APIRouter(prefix="/admin/inventory", tags=["Admin – Inventory"],
                   dependencies=[Depends(get_current_admin)])

@router.post("/", status_code=201)
async def create_inventory(payload: InventoryCreate, db: AsyncSession = Depends(get_db)):
    service = InventoryService(db)
    inv = await service.create_inventory(payload)
    return created_response(data=inv.model_dump(mode="json"), message="Inventory created")

@router.get("/product/{product_id}")
async def get_inventory(product_id: int = Path(..., gt=0),
                         variant_id: Optional[int] = Query(None),
                         db: AsyncSession = Depends(get_db)):
    service = InventoryService(db)
    inv = await service.get_inventory(product_id, variant_id)
    return success_response(data=inv.model_dump(mode="json"))

@router.post("/product/{product_id}/adjust")
async def adjust_stock(product_id: int = Path(..., gt=0),
                        variant_id: Optional[int] = Query(None),
                        payload: StockAdjustment = ...,
                        db: AsyncSession = Depends(get_db)):
    service = InventoryService(db)
    inv = await service.adjust_stock_by_ids(product_id, variant_id, payload)
    return success_response(data=inv.model_dump(mode="json"), message="Stock adjusted")

@router.get("/product/{product_id}/movements")
async def get_movements(product_id: int = Path(..., gt=0),
                          variant_id: Optional[int] = Query(None),
                          pagination: PaginationParams = Depends(PaginationParamsDep),
                          db: AsyncSession = Depends(get_db)):
    service = InventoryService(db)
    movements, total = await service.get_movements(product_id, variant_id, pagination)
    return paginated_response(items=[m.model_dump(mode="json") for m in movements],
                               page=pagination.page, page_size=pagination.page_size, total=total)

@router.get("/low-stock")
async def low_stock_alert(db: AsyncSession = Depends(get_db)):
    service = InventoryService(db)
    items = await service.get_low_stock_items()
    return success_response(data=[i.model_dump(mode="json") for i in items])
