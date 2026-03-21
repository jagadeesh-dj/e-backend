from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from modules.taxes.models import TaxZone, TaxRate


class TaxRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_zone_by_uid(self, uid: str) -> TaxZone | None:
        result = await self.db.execute(
            select(TaxZone).where(TaxZone.uid == uid)
        )
        return result.scalar_one_or_none()

    async def get_zone_by_id(self, zone_id: int) -> TaxZone | None:
        result = await self.db.execute(
            select(TaxZone).where(TaxZone.id == zone_id)
        )
        return result.scalar_one_or_none()

    async def get_all_zones(self) -> list[TaxZone]:
        result = await self.db.execute(
            select(TaxZone).order_by(TaxZone.name)
        )
        return list(result.scalars().all())

    async def get_active_zones(self) -> list[TaxZone]:
        result = await self.db.execute(
            select(TaxZone).where(TaxZone.is_active == True).order_by(TaxZone.name)
        )
        return list(result.scalars().all())

    async def create_zone(self, zone_data: dict) -> TaxZone:
        zone = TaxZone(**zone_data)
        self.db.add(zone)
        await self.db.flush()
        return zone

    async def update_zone(self, zone_id: int, zone_data: dict) -> TaxZone | None:
        zone = await self.get_zone_by_id(zone_id)
        if zone:
            for key, value in zone_data.items():
                setattr(zone, key, value)
            await self.db.flush()
        return zone

    async def delete_zone(self, zone_id: int) -> bool:
        zone = await self.get_zone_by_id(zone_id)
        if zone:
            await self.db.delete(zone)
            await self.db.flush()
            return True
        return False

    async def get_rate_by_id(self, rate_id: int) -> TaxRate | None:
        result = await self.db.execute(
            select(TaxRate).where(TaxRate.id == rate_id)
        )
        return result.scalar_one_or_none()

    async def get_rate_by_uid(self, uid: str) -> TaxRate | None:
        result = await self.db.execute(
            select(TaxRate).where(TaxRate.uid == uid)
        )
        return result.scalar_one_or_none()

    async def get_rates_by_zone(self, zone_id: int) -> list[TaxRate]:
        result = await self.db.execute(
            select(TaxRate)
            .where(TaxRate.zone_id == zone_id)
            .where(TaxRate.is_active == True)
            .order_by(TaxRate.priority)
        )
        return list(result.scalars().all())

    async def get_all_rates(self) -> list[TaxRate]:
        result = await self.db.execute(
            select(TaxRate).order_by(TaxRate.priority)
        )
        return list(result.scalars().all())

    async def create_rate(self, rate_data: dict) -> TaxRate:
        rate = TaxRate(**rate_data)
        self.db.add(rate)
        await self.db.flush()
        return rate

    async def update_rate(self, rate_id: int, rate_data: dict) -> TaxRate | None:
        rate = await self.get_rate_by_id(rate_id)
        if rate:
            for key, value in rate_data.items():
                setattr(rate, key, value)
            await self.db.flush()
        return rate

    async def delete_rate(self, rate_id: int) -> bool:
        rate = await self.get_rate_by_id(rate_id)
        if rate:
            await self.db.delete(rate)
            await self.db.flush()
            return True
        return False
