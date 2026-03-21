from __future__ import annotations
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from typing import Optional, List
from modules.inventory.models import Inventory, StockMovement, StockMovementType
from utils.pagination import PaginationParams

class InventoryRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_by_product(self, product_id: int, variant_id: Optional[int] = None) -> Inventory | None:
        conditions = [Inventory.product_id == product_id]
        if variant_id is not None:
            conditions.append(Inventory.variant_id == variant_id)
        else:
            conditions.append(Inventory.variant_id.is_(None))
        stmt = select(Inventory).where(*conditions)
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_available_qty(self, product_id: int, variant_id: Optional[int] = None) -> int:
        inv = await self.get_by_product(product_id, variant_id)
        if not inv or not inv.track_inventory:
            return 9999  # unlimited
        return max(0, inv.quantity - inv.reserved_qty)

    async def create(self, data: dict) -> Inventory:
        inv = Inventory(**data)
        self.db.add(inv)
        await self.db.flush()
        await self.db.refresh(inv)
        return inv

    async def update(self, inventory_id: int, data: dict) -> Inventory | None:
        stmt = select(Inventory).where(Inventory.id == inventory_id)
        result = await self.db.execute(stmt)
        inv = result.scalar_one_or_none()
        if not inv:
            return None
        for k, v in data.items():
            if v is not None:
                setattr(inv, k, v)
        await self.db.flush()
        await self.db.refresh(inv)
        return inv

    async def adjust_stock(self, inventory_id: int, adjustment: int,
                            movement_type: StockMovementType,
                            reference_id: Optional[str] = None,
                            note: Optional[str] = None) -> Inventory:
        stmt = select(Inventory).where(Inventory.id == inventory_id)
        inv = (await self.db.execute(stmt)).scalar_one_or_none()
        if not inv:
            raise ValueError("Inventory record not found")

        before_qty = inv.quantity
        inv.quantity += adjustment
        after_qty = inv.quantity

        movement = StockMovement(
            inventory_id=inv.id,
            movement_type=movement_type,
            quantity=abs(adjustment),
            before_qty=before_qty,
            after_qty=after_qty,
            reference_id=reference_id,
            note=note,
        )
        self.db.add(movement)
        await self.db.flush()
        await self.db.refresh(inv)
        return inv

    async def get_movements(self, inventory_id: int, pagination: PaginationParams) -> tuple[list, int]:
        stmt = select(StockMovement).where(StockMovement.inventory_id == inventory_id)\
                                    .order_by(StockMovement.created_at.desc())
        total = (await self.db.execute(select(func.count()).select_from(stmt.subquery()))).scalar() or 0
        stmt = stmt.offset(pagination.offset).limit(pagination.page_size)
        result = await self.db.execute(stmt)
        return list(result.scalars().all()), total

    async def get_low_stock(self, threshold: Optional[int] = None) -> List[Inventory]:
        stmt = select(Inventory).where(
            Inventory.track_inventory == True,
            Inventory.quantity <= (threshold or Inventory.reorder_point)
        )
        result = await self.db.execute(stmt)
        return list(result.scalars().all())
