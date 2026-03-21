from __future__ import annotations
from pydantic import BaseModel
from typing import Optional, List
from modules.inventory.models import StockMovementType

class InventoryCreate(BaseModel):
    product_id: int
    variant_id: Optional[int] = None
    quantity: int = 0
    reorder_point: int = 5
    max_stock: Optional[int] = None
    warehouse_location: Optional[str] = None
    track_inventory: bool = True

class InventoryUpdate(BaseModel):
    reorder_point: Optional[int] = None
    max_stock: Optional[int] = None
    warehouse_location: Optional[str] = None
    track_inventory: Optional[bool] = None

class StockAdjustment(BaseModel):
    adjustment: int          # positive = add, negative = deduct
    reason: Optional[str] = None
    reference_id: Optional[str] = None

class InventoryOut(BaseModel):
    id: int
    uid: str
    product_id: int
    variant_id: Optional[int]
    quantity: int
    reserved_qty: int
    available_qty: int = 0
    reorder_point: int
    max_stock: Optional[int]
    warehouse_location: Optional[str]
    track_inventory: bool
    is_low_stock: bool = False

    model_config = {"from_attributes": True}

class StockMovementOut(BaseModel):
    id: int
    uid: str
    movement_type: StockMovementType
    quantity: int
    before_qty: int
    after_qty: int
    reference_id: Optional[str]
    note: Optional[str]

    model_config = {"from_attributes": True}
