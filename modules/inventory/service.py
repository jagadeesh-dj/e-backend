from __future__ import annotations
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional
from core.exceptions import NotFoundException, BadRequestException
from modules.inventory.repository import InventoryRepository
from modules.inventory.models import StockMovementType
from modules.inventory.schemas import (
    InventoryCreate, InventoryUpdate, StockAdjustment, InventoryOut, StockMovementOut
)
from utils.pagination import PaginationParams

class InventoryService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.repo = InventoryRepository(db)

    def _to_out(self, inv) -> InventoryOut:
        available = max(0, inv.quantity - inv.reserved_qty)
        out = InventoryOut.model_validate(inv)
        out.available_qty = available
        out.is_low_stock = available <= inv.reorder_point
        return out

    async def create_inventory(self, payload: InventoryCreate) -> InventoryOut:
        existing = await self.repo.get_by_product(payload.product_id, payload.variant_id)
        if existing:
            raise BadRequestException("Inventory record already exists for this product/variant")
        inv = await self.repo.create(payload.model_dump())
        return self._to_out(inv)

    async def get_inventory(self, product_id: int, variant_id: Optional[int] = None) -> InventoryOut:
        inv = await self.repo.get_by_product(product_id, variant_id)
        if not inv:
            raise NotFoundException("Inventory record not found")
        return self._to_out(inv)

    async def adjust_stock(self, product_uid: str, variant_uid: Optional[str],
                            adjustment: int, reason: Optional[str] = None,
                            reference_id: Optional[str] = None) -> InventoryOut:
        # Resolve product_id / variant_id from UIDs — caller must pass IDs directly in simpler usage
        raise NotImplementedError("Use adjust_stock_by_ids for direct ID-based adjustments")

    async def adjust_stock_by_ids(self, product_id: int, variant_id: Optional[int],
                                   payload: StockAdjustment) -> InventoryOut:
        inv = await self.repo.get_by_product(product_id, variant_id)
        if not inv:
            raise NotFoundException("Inventory record not found")
        if inv.quantity + payload.adjustment < 0:
            raise BadRequestException("Insufficient stock")
        movement_type = StockMovementType.RESTOCK if payload.adjustment > 0 else StockMovementType.ADJUSTMENT
        updated = await self.repo.adjust_stock(inv.id, payload.adjustment,
                                                movement_type, payload.reference_id, payload.reason)
        return self._to_out(updated)

    async def get_movements(self, product_id: int, variant_id: Optional[int],
                             pagination: PaginationParams):
        inv = await self.repo.get_by_product(product_id, variant_id)
        if not inv:
            raise NotFoundException("Inventory record not found")
        movements, total = await self.repo.get_movements(inv.id, pagination)
        return [StockMovementOut.model_validate(m) for m in movements], total

    async def get_low_stock_items(self) -> list[InventoryOut]:
        items = await self.repo.get_low_stock()
        return [self._to_out(i) for i in items]
