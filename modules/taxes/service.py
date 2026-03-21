from sqlalchemy.ext.asyncio import AsyncSession
from modules.taxes.repository import TaxRepository
from modules.taxes import schemas
from core.exceptions import NotFoundException


class TaxService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.repository = TaxRepository(db)

    async def create_zone(self, data: schemas.TaxZoneCreate) -> schemas.TaxZoneOut:
        zone = await self.repository.create_zone(data.model_dump())
        return schemas.TaxZoneOut.model_validate(zone)

    async def get_zone(self, zone_id: int) -> schemas.TaxZoneOut:
        zone = await self.repository.get_zone_by_id(zone_id)
        if not zone:
            raise NotFoundException("Tax zone not found")
        return schemas.TaxZoneOut.model_validate(zone)

    async def get_zone_by_uid(self, uid: str) -> schemas.TaxZoneOut:
        """Get tax zone by uid"""
        zone = await self.repository.get_zone_by_uid(uid)
        if not zone:
            raise NotFoundException("Tax zone not found")
        return schemas.TaxZoneOut.model_validate(zone)

    async def get_all_zones(self, active_only: bool = True) -> list[schemas.TaxZoneOut]:
        zones = await self.repository.get_active_zones() if active_only else await self.repository.get_all_zones()
        return [schemas.TaxZoneOut.model_validate(z) for z in zones]

    async def update_zone(self, zone_id: int, data: schemas.TaxZoneUpdate) -> schemas.TaxZoneOut:
        zone = await self.repository.update_zone(zone_id, data.model_dump(exclude_unset=True))
        if not zone:
            raise NotFoundException("Tax zone not found")
        return schemas.TaxZoneOut.model_validate(zone)

    async def update_zone_by_uid(self, uid: str, data: schemas.TaxZoneUpdate) -> schemas.TaxZoneOut:
        """Update tax zone by uid"""
        zone = await self.repository.get_zone_by_uid(uid)
        if not zone:
            raise NotFoundException("Tax zone not found")
        updated = await self.repository.update_zone(zone.id, data.model_dump(exclude_unset=True))
        if not updated:
            raise NotFoundException("Tax zone not found")
        return schemas.TaxZoneOut.model_validate(updated)

    async def delete_zone(self, zone_id: int) -> bool:
        result = await self.repository.delete_zone(zone_id)
        if not result:
            raise NotFoundException("Tax zone not found")
        return True

    async def delete_zone_by_uid(self, uid: str) -> bool:
        """Delete tax zone by uid"""
        zone = await self.repository.get_zone_by_uid(uid)
        if not zone:
            raise NotFoundException("Tax zone not found")
        result = await self.repository.delete_zone(zone.id)
        if not result:
            raise NotFoundException("Tax zone not found")
        return True

    async def create_rate(self, data: schemas.TaxRateCreate) -> schemas.TaxRateOut:
        zone = await self.repository.get_zone_by_id(data.zone_id)
        if not zone:
            raise NotFoundException("Tax zone not found")

        rate = await self.repository.create_rate(data.model_dump())
        return schemas.TaxRateOut.model_validate(rate)

    async def get_rate(self, rate_id: int) -> schemas.TaxRateOut:
        rate = await self.repository.get_rate_by_id(rate_id)
        if not rate:
            raise NotFoundException("Tax rate not found")
        return schemas.TaxRateOut.model_validate(rate)

    async def get_rate_by_uid(self, uid: str) -> schemas.TaxRateOut:
        """Get tax rate by uid"""
        rate = await self.repository.get_rate_by_uid(uid)
        if not rate:
            raise NotFoundException("Tax rate not found")
        return schemas.TaxRateOut.model_validate(rate)

    async def get_rates_by_zone(self, zone_id: int) -> list[schemas.TaxRateOut]:
        rates = await self.repository.get_rates_by_zone(zone_id)
        return [schemas.TaxRateOut.model_validate(r) for r in rates]

    async def get_all_rates(self) -> list[schemas.TaxRateOut]:
        rates = await self.repository.get_all_rates()
        return [schemas.TaxRateOut.model_validate(r) for r in rates]

    async def update_rate(self, rate_id: int, data: schemas.TaxRateUpdate) -> schemas.TaxRateOut:
        rate = await self.repository.update_rate(rate_id, data.model_dump(exclude_unset=True))
        if not rate:
            raise NotFoundException("Tax rate not found")
        return schemas.TaxRateOut.model_validate(rate)

    async def update_rate_by_uid(self, uid: str, data: schemas.TaxRateUpdate) -> schemas.TaxRateOut:
        """Update tax rate by uid"""
        rate = await self.repository.get_rate_by_uid(uid)
        if not rate:
            raise NotFoundException("Tax rate not found")
        updated = await self.repository.update_rate(rate.id, data.model_dump(exclude_unset=True))
        if not updated:
            raise NotFoundException("Tax rate not found")
        return schemas.TaxRateOut.model_validate(updated)

    async def delete_rate(self, rate_id: int) -> bool:
        result = await self.repository.delete_rate(rate_id)
        if not result:
            raise NotFoundException("Tax rate not found")
        return True

    async def delete_rate_by_uid(self, uid: str) -> bool:
        """Delete tax rate by uid"""
        rate = await self.repository.get_rate_by_uid(uid)
        if not rate:
            raise NotFoundException("Tax rate not found")
        result = await self.repository.delete_rate(rate.id)
        if not result:
            raise NotFoundException("Tax rate not found")
        return True

    async def calculate_tax(self, zone_id: int, amount: float) -> dict:
        rates = await self.repository.get_rates_by_zone(zone_id)
        
        total_tax = 0
        tax_breakdown = []
        
        for rate in rates:
            if rate.is_compound:
                tax_amount = (amount + total_tax) * (float(rate.rate) / 100)
            else:
                tax_amount = amount * (float(rate.rate) / 100)
            
            total_tax += tax_amount
            tax_breakdown.append({
                "name": rate.name,
                "rate": float(rate.rate),
                "amount": round(tax_amount, 2)
            })
        
        return {
            "subtotal": amount,
            "total_tax": round(total_tax, 2),
            "grand_total": round(amount + total_tax, 2),
            "breakdown": tax_breakdown
        }
