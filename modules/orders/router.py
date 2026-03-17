from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from db.session import get_db
from modules.orders.service import OrderService
from modules.orders.schemas import OrderCreate, OrderOut, OrderListOut, CancelOrderRequest
from dependencies import get_current_user
from utils.pagination import PaginationParams
from core.responses import success_response, created_response, paginated_response

router = APIRouter(prefix="/orders", tags=["Orders"])


@router.post("/", status_code=201)
async def place_order(
    payload: OrderCreate,
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    order = await OrderService(db).place_order(current_user.id, payload)
    return created_response(
        data=order.model_dump() if hasattr(order, 'model_dump') else dict(order),
        message="Order placed successfully"
    )


@router.get("/")
async def list_orders(
    pagination: PaginationParams = Depends(),
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    orders, total = await OrderService(db).get_user_orders(
        current_user.id, pagination.page, pagination.page_size
    )

    return paginated_response(
        items=orders,
        page=pagination.page,
        page_size=pagination.page_size,
        total=total,
        message="Orders retrieved successfully"
    )

@router.get("/{order_number}")
async def get_order(
    order_number: str,
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    order = await OrderService(db).get_order_by_number(order_number, current_user.id)
    order_with_products = await OrderService(db)._build_order_with_products(order)
    return success_response(
        data=order_with_products,
        message="Order retrieved successfully"
    )


@router.post("/{order_id}/cancel")
async def cancel_order(
    order_id: int,
    payload: CancelOrderRequest,
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    order = await OrderService(db).cancel_order(order_id, current_user.id, payload)
    return success_response(
        data=order.model_dump() if hasattr(order, 'model_dump') else dict(order),
        message="Order cancelled successfully"
    )


@router.get("/{order_number}/tracking")
async def get_order_tracking(
    order_number: str,
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    tracking = await OrderService(db).get_order_tracking(order_number, current_user.id)
    return success_response(
        data=tracking.model_dump() if hasattr(tracking, 'model_dump') else dict(tracking),
        message="Order tracking retrieved successfully"
    )
