from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from modules.inventory.models import Inventory, StockMovement, MovementType


class InventoryRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_by_product_variant(self, product_id: int, variant_id: int = None) -> Inventory | None:
        query = select(Inventory).where(Inventory.product_id == product_id)
        if variant_id is None:
            query = query.where(Inventory.variant_id == None)
        else:
            query = query.where(Inventory.variant_id == variant_id)
        result = await self.db.execute(query)
        return result.scalar_one_or_none()

    async def create(self, product_id: int, variant_id: int = None, quantity: int = 0) -> Inventory:
        inventory = Inventory(
            product_id=product_id,
            variant_id=variant_id,
            quantity=quantity,
        )
        self.db.add(inventory)
        await self.db.flush()
        return inventory

    async def update_quantity(self, inventory_id: int, quantity: int) -> Inventory | None:
        result = await self.db.execute(
            select(Inventory).where(Inventory.id == inventory_id)
        )
        inventory = result.scalar_one_or_none()
        if inventory:
            inventory.quantity = quantity
            await self.db.flush()
        return inventory

    async def reserve_stock(self, product_id: int, variant_id: int, quantity: int, reference_id: int = None) -> bool:
        inventory = await self.get_by_product_variant(product_id, variant_id)
        if not inventory:
            return False
        
        available = inventory.quantity - inventory.reserved_qty
        if available >= quantity:
            inventory.reserved_qty += quantity
            
            # Record movement
            movement = StockMovement(
                inventory_id=inventory.id,
                type=MovementType.RESERVE,
                quantity=quantity,
                reference_id=reference_id,
            )
            self.db.add(movement)
            await self.db.flush()
            return True
        return False

    async def release_stock(self, product_id: int, variant_id: int, quantity: int) -> bool:
        inventory = await self.get_by_product_variant(product_id, variant_id)
        if not inventory:
            return False
        
        if inventory.reserved_qty >= quantity:
            inventory.reserved_qty -= quantity
            inventory.quantity -= quantity
            
            # Record movement
            movement = StockMovement(
                inventory_id=inventory.id,
                type=MovementType.RELEASE,
                quantity=quantity,
            )
            self.db.add(movement)
            await self.db.flush()
            return True
        return False

    async def get_available_qty(self, product_id: int, variant_id: int = None) -> int:
        inventory = await self.get_by_product_variant(product_id, variant_id)
        if not inventory:
            return 0
        return inventory.quantity - inventory.reserved_qty

    async def get_low_stock_products(self, threshold: int = 10) -> list[Inventory]:
        result = await self.db.execute(
            select(Inventory).where(
                Inventory.quantity <= Inventory.low_stock_alert,
                Inventory.low_stock_alert <= threshold
            )
        )
        return list(result.scalars().all())
