from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from db.session import get_db
from modules.inventory.service import InventoryService
from modules.inventory.schemas import InventoryOut, AdjustStockRequest
from dependencies import get_current_admin

router = APIRouter(prefix="/inventory", tags=["Inventory"])


@router.get("/product/{product_id}")
async def get_product_inventory(
    product_id: int,
    variant_id: int = None,
    db: AsyncSession = Depends(get_db)
):
    """Get inventory for a product"""
    service = InventoryService(db)
    available = await service.get_available_qty(product_id, variant_id)
    return {"product_id": product_id, "variant_id": variant_id, "available": available}


@router.post("/adjust")
async def adjust_stock(
    payload: AdjustStockRequest,
    current_user=Depends(get_current_admin),
    db: AsyncSession = Depends(get_db)
):
    """Adjust stock quantity (admin only)"""
    service = InventoryService(db)
    inventory = await service.adjust_stock(
        payload.product_id,
        payload.variant_id,
        payload.adjustment,
        payload.reason
    )
    return inventory


@router.get("/low-stock")
async def get_low_stock(
    current_user=Depends(get_current_admin),
    db: AsyncSession = Depends(get_db)
):
    """Get low stock products (admin only)"""
    from modules.inventory.repository import InventoryRepository
    repo = InventoryRepository(db)
    products = await repo.get_low_stock_products()
    return {"items": products, "total": len(products)}
