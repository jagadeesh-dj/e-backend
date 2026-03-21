from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class TaxZoneBase(BaseModel):
    name: str
    country: str
    state: Optional[str] = None
    postal_code: Optional[str] = None
    is_active: Optional[bool] = True


class TaxZoneCreate(TaxZoneBase):
    pass


class TaxZoneUpdate(BaseModel):
    uid: Optional[str] = None
    name: Optional[str] = None
    country: Optional[str] = None
    state: Optional[str] = None
    postal_code: Optional[str] = None
    is_active: Optional[bool] = None


class TaxZoneOut(TaxZoneBase):
    id: int
    uid: str
    created_at: datetime

    class Config:
        from_attributes = True


class TaxRateBase(BaseModel):
    zone_id: int
    name: str
    rate: float
    is_compound: Optional[bool] = False
    is_active: Optional[bool] = True
    priority: Optional[int] = 0


class TaxRateCreate(TaxRateBase):
    pass


class TaxRateUpdate(BaseModel):
    uid: Optional[str] = None
    zone_id: Optional[int] = None
    name: Optional[str] = None
    rate: Optional[float] = None
    is_compound: Optional[bool] = None
    is_active: Optional[bool] = None
    priority: Optional[int] = None


class TaxRateOut(TaxRateBase):
    id: int
    uid: str
    created_at: datetime

    class Config:
        from_attributes = True
