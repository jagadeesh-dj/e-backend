from sqlalchemy.ext.asyncio import AsyncSession
from modules.shipping.repository import ShippingRepository
from modules.shipping import schemas
from core.exceptions import NotFoundException, ConflictException


class ShippingService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.repository = ShippingRepository(db)

    async def create_zone(self, data: schemas.ShippingZoneCreate) -> schemas.ShippingZoneOut:
        existing = await self.repository.get_zone_by_name(data.name)
        if existing:
            raise ConflictException("Shipping zone with this name already exists")
        
        zone = await self.repository.create_zone(data.model_dump())
        return schemas.ShippingZoneOut.model_validate(zone)

    async def get_zone(self, zone_id: int) -> schemas.ShippingZoneOut:
        zone = await self.repository.get_zone_by_id(zone_id)
        if not zone:
            raise NotFoundException("Shipping zone not found")
        return schemas.ShippingZoneOut.model_validate(zone)

    async def get_all_zones(self, active_only: bool = True) -> list[schemas.ShippingZoneOut]:
        zones = await self.repository.get_active_zones() if active_only else await self.repository.get_all_zones()
        return [schemas.ShippingZoneOut.model_validate(z) for z in zones]

    async def update_zone(self, zone_id: int, data: schemas.ShippingZoneUpdate) -> schemas.ShippingZoneOut:
        zone = await self.repository.update_zone(zone_id, data.model_dump(exclude_unset=True))
        if not zone:
            raise NotFoundException("Shipping zone not found")
        return schemas.ShippingZoneOut.model_validate(zone)

    async def delete_zone(self, zone_id: int) -> bool:
        result = await self.repository.delete_zone(zone_id)
        if not result:
            raise NotFoundException("Shipping zone not found")
        return True

    async def create_method(self, data: schemas.ShippingMethodCreate) -> schemas.ShippingMethodOut:
        method = await self.repository.create_method(data.model_dump())
        return schemas.ShippingMethodOut.model_validate(method)

    async def get_method(self, method_id: int) -> schemas.ShippingMethodOut:
        method = await self.repository.get_method_by_id(method_id)
        if not method:
            raise NotFoundException("Shipping method not found")
        return schemas.ShippingMethodOut.model_validate(method)

    async def get_all_methods(self, active_only: bool = True) -> list[schemas.ShippingMethodOut]:
        methods = await self.repository.get_active_methods() if active_only else await self.repository.get_all_methods()
        return [schemas.ShippingMethodOut.model_validate(m) for m in methods]

    async def update_method(self, method_id: int, data: schemas.ShippingMethodUpdate) -> schemas.ShippingMethodOut:
        method = await self.repository.update_method(method_id, data.model_dump(exclude_unset=True))
        if not method:
            raise NotFoundException("Shipping method not found")
        return schemas.ShippingMethodOut.model_validate(method)

    async def delete_method(self, method_id: int) -> bool:
        result = await self.repository.delete_method(method_id)
        if not result:
            raise NotFoundException("Shipping method not found")
        return True

    async def create_rate(self, data: schemas.ShippingRateCreate) -> schemas.ShippingRateOut:
        zone = await self.repository.get_zone_by_id(data.zone_id)
        if not zone:
            raise NotFoundException("Shipping zone not found")
        
        method = await self.repository.get_method_by_id(data.method_id)
        if not method:
            raise NotFoundException("Shipping method not found")
        
        rate = await self.repository.create_rate(data.model_dump())
        return schemas.ShippingRateOut.model_validate(rate)

    async def get_rate(self, rate_id: int) -> schemas.ShippingRateOut:
        rate = await self.repository.get_rate_by_id(rate_id)
        if not rate:
            raise NotFoundException("Shipping rate not found")
        return schemas.ShippingRateOut.model_validate(rate)

    async def get_rates_by_zone(self, zone_id: int) -> list[schemas.ShippingRateOut]:
        rates = await self.repository.get_rates_by_zone(zone_id)
        return [schemas.ShippingRateOut.model_validate(r) for r in rates]

    async def get_all_rates(self) -> list[schemas.ShippingRateOut]:
        rates = await self.repository.get_all_rates()
        return [schemas.ShippingRateOut.model_validate(r) for r in rates]

    async def update_rate(self, rate_id: int, data: schemas.ShippingRateUpdate) -> schemas.ShippingRateOut:
        rate = await self.repository.update_rate(rate_id, data.model_dump(exclude_unset=True))
        if not rate:
            raise NotFoundException("Shipping rate not found")
        return schemas.ShippingRateOut.model_validate(rate)

    async def delete_rate(self, rate_id: int) -> bool:
        result = await self.repository.delete_rate(rate_id)
        if not result:
            raise NotFoundException("Shipping rate not found")
        return True

    async def calculate_shipping(self, zone_id: int, order_amount: float, weight: float = 0) -> dict | None:
        rates = await self.repository.get_rates_by_zone(zone_id)
        
        for rate in rates:
            if (rate.min_weight <= (weight or 0) <= (rate.max_weight or float('inf'))) and \
               (rate.min_order_amount <= order_amount <= (rate.max_order_amount or float('inf'))):
                return {
                    "rate_id": rate.id,
                    "price": float(rate.price),
                    "currency": "INR"
                }
        return None
