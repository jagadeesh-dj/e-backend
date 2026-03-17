from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from modules.orders.models import Order
from modules.users.models import User, UserRole
from modules.products.models import Product
from modules.admin.schemas import DashboardStats, UserCreateAdmin
from core.exceptions import NotFoundException, BadRequestException
from core.security import security_manager
import uuid


class AdminService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_dashboard_stats(self) -> DashboardStats:
        # Total users
        users_result = await self.db.execute(select(func.count()).select_from(User))
        total_users = users_result.scalar() or 0
        
        # Total orders
        orders_result = await self.db.execute(select(func.count()).select_from(Order))
        total_orders = orders_result.scalar() or 0
        
        # Pending orders
        pending_result = await self.db.execute(
            select(func.count()).select_from(Order).where(Order.status == "pending")
        )
        pending_orders = pending_result.scalar() or 0
        
        # Total revenue (completed orders)
        revenue_result = await self.db.execute(
            select(func.sum(Order.total_amount)).where(Order.payment_status == "paid")
        )
        total_revenue = float(revenue_result.scalar() or 0)
        
        # Low stock products (would check inventory)
        low_stock_products = 0
        
        return DashboardStats(
            total_users=total_users,
            total_orders=total_orders,
            total_revenue=total_revenue,
            pending_orders=pending_orders,
            low_stock_products=low_stock_products,
        )

    async def list_all_orders(self, status: str = None, page: int = 1, page_size: int = 20):
        offset = (page - 1) * page_size
        
        query = select(Order).order_by(Order.created_at.desc()).offset(offset).limit(page_size)
        
        if status:
            query = query.where(Order.status == status)
        
        result = await self.db.execute(query)
        orders = result.scalars().all()
        
        # Get total count
        count_query = select(func.count()).select_from(Order)
        if status:
            count_query = count_query.where(Order.status == status)
        total_result = await self.db.execute(count_query)
        total = total_result.scalar()
        
        return {"items": list(orders), "total": total, "page": page, "page_size": page_size}

    async def update_order_status(self, order_id: int, status: str):
        result = await self.db.execute(
            select(Order).where(Order.id == order_id)
        )
        order = result.scalar_one_or_none()
        
        if not order:
            raise NotFoundException("Order not found")
        
        order.status = status
        await self.db.flush()
        
        return order

    async def list_users(self, page: int = 1, page_size: int = 20, role: str = None):
        offset = (page - 1) * page_size
        
        query = select(User).order_by(User.created_at.desc()).offset(offset).limit(page_size)
        
        if role:
            try:
                user_role = UserRole(role)
                query = query.where(User.role == user_role)
            except ValueError:
                pass
        
        result = await self.db.execute(query)
        users = result.scalars().all()
        
        # Get total count
        count_query = select(func.count()).select_from(User)
        if role:
            try:
                user_role = UserRole(role)
                count_query = count_query.where(User.role == user_role)
            except ValueError:
                pass
        total_result = await self.db.execute(count_query)
        total = total_result.scalar()
        
        return {"items": list(users), "total": total, "page": page, "page_size": page_size}

    async def toggle_user_status(self, user_id: int):
        result = await self.db.execute(
            select(User).where(User.id == user_id)
        )
        user = result.scalar_one_or_none()
        
        if not user:
            raise NotFoundException("User not found")
        
        user.is_active = not user.is_active
        await self.db.flush()
        
        return {"message": f"User status changed to {user.is_active}"}

    async def get_low_stock_products(self):
        # Would query inventory for low stock products
        return {"items": [], "total": 0}

    async def get_revenue_report(self, period: str = "monthly"):
        # Would calculate revenue based on period
        return {"period": period, "revenue": 0, "orders": 0}

    async def create_user(self, user_data: UserCreateAdmin):
        # Check if email already exists
        result = await self.db.execute(
            select(User).where(User.email == user_data.email)
        )
        existing_user = result.scalar_one_or_none()
        if existing_user:
            raise BadRequestException("Email already registered")
        
        # Check if phone exists
        if user_data.phone:
            result = await self.db.execute(
                select(User).where(User.phone == user_data.phone)
            )
            existing_user = result.scalar_one_or_none()
            if existing_user:
                raise BadRequestException("Phone already registered")
        
        hashed_password = security_manager.hash_password(user_data.password)
        
        user = User(
            uid=str(uuid.uuid4()),
            email=user_data.email,
            phone=user_data.phone,
            hashed_password=hashed_password,
            first_name=user_data.first_name,
            last_name=user_data.last_name,
            role=user_data.role,
            is_active=True,
            is_verified=True,
        )
        
        self.db.add(user)
        await self.db.flush()
        await self.db.refresh(user)
        
        return user