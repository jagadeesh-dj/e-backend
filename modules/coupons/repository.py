from sqlalchemy import select, and_
from sqlalchemy.ext.asyncio import AsyncSession
from modules.coupons.models import Coupon, CouponUsage


class CouponRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_by_id(self, coupon_id: int) -> Coupon | None:
        result = await self.db.execute(
            select(Coupon).where(Coupon.id == coupon_id)
        )
        return result.scalar_one_or_none()

    async def get_by_uid(self, uid: str) -> Coupon | None:
        result = await self.db.execute(
            select(Coupon).where(Coupon.uid == uid)
        )
        return result.scalar_one_or_none()

    async def get_by_code(self, code: str) -> Coupon | None:
        result = await self.db.execute(
            select(Coupon).where(Coupon.code == code)
        )
        return result.scalar_one_or_none()

    async def get_all(self) -> list[Coupon]:
        result = await self.db.execute(
            select(Coupon).order_by(Coupon.created_at.desc())
        )
        return list(result.scalars().all())

    async def create(self, coupon_data: dict) -> Coupon:
        coupon = Coupon(**coupon_data)
        self.db.add(coupon)
        await self.db.flush()
        return coupon

    async def update(self, coupon_id: int, coupon_data: dict) -> Coupon | None:
        coupon = await self.get_by_id(coupon_id)
        if coupon:
            for key, value in coupon_data.items():
                setattr(coupon, key, value)
            await self.db.flush()
        return coupon

    async def increment_usage(self, coupon_id: int) -> None:
        coupon = await self.get_by_id(coupon_id)
        if coupon:
            coupon.usage_count += 1
            await self.db.flush()

    async def get_user_usage_count(self, coupon_id: int, user_id: int) -> int:
        result = await self.db.execute(
            select(CouponUsage).where(
                and_(
                    CouponUsage.coupon_id == coupon_id,
                    CouponUsage.user_id == user_id
                )
            )
        )
        usages = result.scalars().all()
        return len(list(usages))

    async def get_usage_by_uid(self, uid: str) -> CouponUsage | None:
        result = await self.db.execute(
            select(CouponUsage).where(CouponUsage.uid == uid)
        )
        return result.scalar_one_or_none()