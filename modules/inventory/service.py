from sqlalchemy.ext.asyncio import AsyncSession
from modules.inventory.repository import InventoryRepository
from core.exceptions import BadRequestException


class InventoryService:
    def __init__(self, db: AsyncSession):
        self.repo = InventoryRepository(db)

    async def reserve_stock(self, product_id: int, variant_id: int, quantity: int, order_id: int = None) -> bool:
        """Reserve stock for an order"""
        reserved = await self.repo.reserve_stock(product_id, variant_id, quantity, order_id)
        if not reserved:
            raise BadRequestException("Insufficient stock available")
        return True

    async def release_stock(self, product_id: int, variant_id: int, quantity: int) -> bool:
        """Release reserved stock (e.g., on order cancellation)"""
        released = await self.repo.release_stock(product_id, variant_id, quantity)
        if not released:
            raise BadRequestException("Failed to release stock")
        return True

    async def get_available_qty(self, product_id: int, variant_id: int = None) -> int:
        """Get available quantity for a product"""
        return await self.repo.get_available_qty(product_id, variant_id)

    async def check_stock(self, items: list[dict]) -> tuple[bool, str]:
        """Check if all items have sufficient stock"""
        for item in items:
            available = await self.repo.get_available_qty(item["product_id"], item.get("variant_id"))
            if available < item["quantity"]:
                return False, f"Insufficient stock for product ID {item['product_id']}"
        return True, "Stock available"

    async def adjust_stock(self, product_id: int, variant_id: int, adjustment: int, reason: str = None):
        """Adjust stock quantity (for admin use)"""
        inventory = await self.repo.get_by_product_variant(product_id, variant_id)
        if not inventory:
            inventory = await self.repo.create(product_id, variant_id, adjustment)
        else:
            new_qty = inventory.quantity + adjustment
            if new_qty < 0:
                raise BadRequestException("Stock cannot be negative")
            await self.repo.update_quantity(inventory.id, new_qty)
        return inventory
