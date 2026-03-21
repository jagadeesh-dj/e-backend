from __future__ import annotations
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from sqlalchemy.orm import selectinload
from typing import Optional, List
from modules.orders.models import Order, OrderItem, OrderTracking, OrderStatus, WishlistItem
from utils.pagination import PaginationParams
import uuid

class OrderRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    def _base_query(self):
        return select(Order).options(
            selectinload(Order.items),
            selectinload(Order.tracking),
        )

    async def get_by_id(self, order_id: int) -> Order | None:
        result = await self.db.execute(self._base_query().where(Order.id == order_id))
        return result.scalar_one_or_none()

    async def get_by_uid(self, uid: str) -> Order | None:
        result = await self.db.execute(self._base_query().where(Order.uid == uid))
        return result.scalar_one_or_none()

    async def get_by_order_number(self, order_number: str) -> Order | None:
        result = await self.db.execute(self._base_query().where(Order.order_number == order_number))
        return result.scalar_one_or_none()

    async def get_user_orders(self, user_id: int, pagination: PaginationParams,
                               status: Optional[OrderStatus] = None) -> tuple[List[Order], int]:
        conditions = [Order.user_id == user_id]
        if status:
            conditions.append(Order.status == status)
        stmt = self._base_query().where(*conditions).order_by(Order.created_at.desc())
        total = (await self.db.execute(select(func.count()).select_from(stmt.subquery()))).scalar() or 0
        stmt = stmt.offset(pagination.offset).limit(pagination.page_size)
        result = await self.db.execute(stmt)
        return list(result.scalars().all()), total

    async def get_all_orders(self, pagination: PaginationParams,
                              status: Optional[OrderStatus] = None,
                              user_id: Optional[int] = None) -> tuple[List[Order], int]:
        conditions = []
        if status:
            conditions.append(Order.status == status)
        if user_id:
            conditions.append(Order.user_id == user_id)
        stmt = self._base_query()
        if conditions:
            stmt = stmt.where(*conditions)
        stmt = stmt.order_by(Order.created_at.desc())
        total = (await self.db.execute(select(func.count()).select_from(stmt.subquery()))).scalar() or 0
        stmt = stmt.offset(pagination.offset).limit(pagination.page_size)
        result = await self.db.execute(stmt)
        return list(result.scalars().all()), total

    async def create(self, order_data: dict, items_data: list[dict]) -> Order:
        order_data["order_number"] = f"ORD-{uuid.uuid4().hex[:10].upper()}"
        order = Order(**order_data)
        self.db.add(order)
        await self.db.flush()
        for item in items_data:
            item["order_id"] = order.id
            self.db.add(OrderItem(**item))
        self.db.add(OrderTracking(order_id=order.id, status=order.status, message="Order placed"))
        await self.db.flush()
        await self.db.refresh(order)
        return order

    async def update_status(self, order_id: int, status: OrderStatus, message: Optional[str] = None) -> Order | None:
        order = await self.get_by_id(order_id)
        if not order:
            return None
        order.status = status
        self.db.add(OrderTracking(order_id=order_id, status=status, message=message))
        await self.db.flush()
        await self.db.refresh(order)
        return order

    async def get_stats(self) -> dict:
        total = (await self.db.execute(select(func.count(Order.id)))).scalar() or 0
        revenue = (await self.db.execute(
            select(func.sum(Order.total_amount)).where(Order.status == OrderStatus.DELIVERED)
        )).scalar() or 0
        return {"total_orders": total, "total_revenue": float(revenue)}
