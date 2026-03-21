from __future__ import annotations
from fastapi import APIRouter, Depends, Path, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional
from db.session import get_db
from dependencies import get_current_user, get_current_admin
from core.responses import success_response, created_response, paginated_response
from utils.pagination import PaginationParams, PaginationParamsDep
from modules.orders.service import OrderService
from modules.orders.schemas import OrderCreate, OrderStatusUpdate
from modules.orders.models import OrderStatus

admin_router = APIRouter(prefix="/admin/orders", tags=["Admin – Orders"], dependencies=[Depends(get_current_admin)])
user_router  = APIRouter(prefix="/orders", tags=["Orders"])

@user_router.post("/", status_code=201)
async def create_order(payload: OrderCreate, db: AsyncSession = Depends(get_db),
                        current_user=Depends(get_current_user)):
    service = OrderService(db)
    order = await service.create_order(current_user["id"], payload)
    return created_response(data=order.model_dump(mode="json"), message="Order placed successfully")

@user_router.get("/")
async def my_orders(pagination: PaginationParams = Depends(PaginationParamsDep),
                    status: Optional[OrderStatus] = Query(None),
                    db: AsyncSession = Depends(get_db),
                    current_user=Depends(get_current_user)):
    service = OrderService(db)
    result = await service.get_user_orders(current_user["id"], pagination, status)
    return paginated_response(items=[o.model_dump(mode="json") for o in result.items],
                               page=result.page, page_size=result.page_size, total=result.total)

@user_router.get("/{order_id}")
async def get_order(order_id: int = Path(..., gt=0), db: AsyncSession = Depends(get_db),
                     current_user=Depends(get_current_user)):
    service = OrderService(db)
    order = await service.get_order(order_id)
    return success_response(data=order.model_dump(mode="json"))

@user_router.post("/{order_id}/cancel")
async def cancel_order(order_id: int = Path(..., gt=0), db: AsyncSession = Depends(get_db),
                        current_user=Depends(get_current_user)):
    service = OrderService(db)
    order = await service.cancel_order(order_id, current_user["id"])
    return success_response(data=order.model_dump(mode="json"), message="Order cancelled")

@admin_router.get("/")
async def admin_list_orders(pagination: PaginationParams = Depends(PaginationParamsDep),
                             status: Optional[OrderStatus] = Query(None),
                             user_id: Optional[int] = Query(None),
                             db: AsyncSession = Depends(get_db)):
    service = OrderService(db)
    result = await service.get_all_orders(pagination, status, user_id)
    return paginated_response(items=[o.model_dump(mode="json") for o in result.items],
                               page=result.page, page_size=result.page_size, total=result.total)

@admin_router.put("/{order_id}/status")
async def update_order_status(order_id: int = Path(..., gt=0), payload: OrderStatusUpdate = ...,
                               db: AsyncSession = Depends(get_db)):
    service = OrderService(db)
    order = await service.update_status(order_id, payload)
    return success_response(data=order.model_dump(mode="json"), message="Status updated")

router = APIRouter()
router.include_router(admin_router)
router.include_router(user_router)
