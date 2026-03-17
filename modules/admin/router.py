from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from db.session import get_db
from dependencies import get_current_admin, get_current_superadmin
from modules.admin.service import AdminService
from modules.admin.schemas import DashboardStats, OrderStatusUpdate, UserStatusUpdate, UserCreateAdmin
from modules.users.schemas import UserOut

router = APIRouter(
    prefix="/admin",
    tags=["Admin"],
    dependencies=[Depends(get_current_admin)],
)


@router.get("/dashboard", response_model=DashboardStats)
async def dashboard_stats(db: AsyncSession = Depends(get_db)):
    """Revenue, orders, users, low-stock products summary."""
    return await AdminService(db).get_dashboard_stats()


@router.get("/orders")
async def list_all_orders(
    status: str | None = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1),
    db: AsyncSession = Depends(get_db),
):
    return await AdminService(db).list_all_orders(status, page, page_size)


@router.put("/orders/{order_id}/status")
async def update_order_status(
    order_id: int,
    payload: OrderStatusUpdate,
    db: AsyncSession = Depends(get_db),
):
    return await AdminService(db).update_order_status(order_id, payload.status)


@router.get("/users")
async def list_users(
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1),
    role: str | None = Query(None),
    db: AsyncSession = Depends(get_db),
):
    return await AdminService(db).list_users(page, page_size, role=role)


@router.put("/users/{user_id}/toggle-status")
async def toggle_user_status(
    user_id: int,
    db: AsyncSession = Depends(get_db),
):
    return await AdminService(db).toggle_user_status(user_id)


@router.get("/inventory/low-stock")
async def low_stock_report(db: AsyncSession = Depends(get_db)):
    return await AdminService(db).get_low_stock_products()


@router.get("/revenue")
async def revenue_report(
    period: str = Query("monthly", enum=["daily", "weekly", "monthly"]),
    db: AsyncSession = Depends(get_db),
):
    return await AdminService(db).get_revenue_report(period)


superadmin_router = APIRouter(
    prefix="/superadmin",
    tags=["SuperAdmin"],
    dependencies=[Depends(get_current_superadmin)],
)


@superadmin_router.post("/users", response_model=UserOut, status_code=201)
async def create_user(
    user_data: UserCreateAdmin,
    db: AsyncSession = Depends(get_db),
):
    return await AdminService(db).create_user(user_data)