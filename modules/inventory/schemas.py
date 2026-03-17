from pydantic import BaseModel
from datetime import datetime
from typing import Optional


class InventoryBase(BaseModel):
    product_id: int
    variant_id: Optional[int] = None
    quantity: int = 0
    low_stock_alert: int = 10


class InventoryCreate(InventoryBase):
    pass


class InventoryUpdate(BaseModel):
    quantity: Optional[int] = None
    low_stock_alert: Optional[int] = None


class InventoryOut(InventoryBase):
    id: int
    reserved_qty: int
    
    class Config:
        from_attributes = True


class StockMovementBase(BaseModel):
    inventory_id: int
    type: str
    quantity: int
    reference_id: Optional[int] = None
    notes: Optional[str] = None


class StockMovementOut(StockMovementBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True


class AdjustStockRequest(BaseModel):
    product_id: int
    variant_id: Optional[int] = None
    adjustment: int
    reason: Optional[str] = None
