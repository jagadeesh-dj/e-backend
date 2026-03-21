from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from modules.shipping.models import ShippingZone, ShippingMethod, ShippingRate


class ShippingRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_zone_by_uid(self, uid: str) -> ShippingZone | None:
        result = await self.db.execute(
            select(ShippingZone).where(ShippingZone.uid == uid)
        )
        return result.scalar_one_or_none()

    async def get_zone_by_id(self, zone_id: int) -> ShippingZone | None:
        result = await self.db.execute(
            select(ShippingZone).where(ShippingZone.id == zone_id)
        )
        return result.scalar_one_or_none()

    async def get_zone_by_name(self, name: str) -> ShippingZone | None:
        result = await self.db.execute(
            select(ShippingZone).where(ShippingZone.name == name)
        )
        return result.scalar_one_or_none()

    async def get_all_zones(self) -> list[ShippingZone]:
        result = await self.db.execute(
            select(ShippingZone).order_by(ShippingZone.sort_order, ShippingZone.name)
        )
        return list(result.scalars().all())

    async def get_active_zones(self) -> list[ShippingZone]:
        result = await self.db.execute(
            select(ShippingZone)
            .where(ShippingZone.is_active == True)
            .order_by(ShippingZone.sort_order, ShippingZone.name)
        )
        return list(result.scalars().all())

    async def create_zone(self, zone_data: dict) -> ShippingZone:
        zone = ShippingZone(**zone_data)
        self.db.add(zone)
        await self.db.flush()
        return zone

    async def update_zone(self, zone_id: int, zone_data: dict) -> ShippingZone | None:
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

    async def get_method_by_id(self, method_id: int) -> ShippingMethod | None:
        result = await self.db.execute(
            select(ShippingMethod).where(ShippingMethod.id == method_id)
        )
        return result.scalar_one_or_none()

    async def get_method_by_uid(self, uid: str) -> ShippingMethod | None:
        result = await self.db.execute(
            select(ShippingMethod).where(ShippingMethod.uid == uid)
        )
        return result.scalar_one_or_none()

    async def get_all_methods(self) -> list[ShippingMethod]:
        result = await self.db.execute(
            select(ShippingMethod).order_by(ShippingMethod.name)
        )
        return list(result.scalars().all())

    async def get_active_methods(self) -> list[ShippingMethod]:
        result = await self.db.execute(
            select(ShippingMethod)
            .where(ShippingMethod.is_active == True)
            .order_by(ShippingMethod.name)
        )
        return list(result.scalars().all())

    async def create_method(self, method_data: dict) -> ShippingMethod:
        method = ShippingMethod(**method_data)
        self.db.add(method)
        await self.db.flush()
        return method

    async def update_method(self, method_id: int, method_data: dict) -> ShippingMethod | None:
        method = await self.get_method_by_id(method_id)
        if method:
            for key, value in method_data.items():
                setattr(method, key, value)
            await self.db.flush()
        return method

    async def delete_method(self, method_id: int) -> bool:
        method = await self.get_method_by_id(method_id)
        if method:
            await self.db.delete(method)
            await self.db.flush()
            return True
        return False

    async def get_rate_by_id(self, rate_id: int) -> ShippingRate | None:
        result = await self.db.execute(
            select(ShippingRate).where(ShippingRate.id == rate_id)
        )
        return result.scalar_one_or_none()

    async def get_rate_by_uid(self, uid: str) -> ShippingRate | None:
        result = await self.db.execute(
            select(ShippingRate).where(ShippingRate.uid == uid)
        )
        return result.scalar_one_or_none()

    async def get_rates_by_zone(self, zone_id: int) -> list[ShippingRate]:
        result = await self.db.execute(
            select(ShippingRate)
            .where(ShippingRate.zone_id == zone_id)
            .where(ShippingRate.is_active == True)
        )
        return list(result.scalars().all())

    async def get_rates_by_method(self, method_id: int) -> list[ShippingRate]:
        result = await self.db.execute(
            select(ShippingRate)
            .where(ShippingRate.method_id == method_id)
            .where(ShippingRate.is_active == True)
        )
        return list(result.scalars().all())

    async def get_all_rates(self) -> list[ShippingRate]:
        result = await self.db.execute(
            select(ShippingRate).order_by(ShippingRate.price)
        )
        return list(result.scalars().all())

    async def create_rate(self, rate_data: dict) -> ShippingRate:
        rate = ShippingRate(**rate_data)
        self.db.add(rate)
        await self.db.flush()
        return rate

    async def update_rate(self, rate_id: int, rate_data: dict) -> ShippingRate | None:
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
