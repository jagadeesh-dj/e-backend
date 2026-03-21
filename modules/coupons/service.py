from sqlalchemy.ext.asyncio import AsyncSession
from modules.coupons.repository import CouponRepository
from modules.coupons.schemas import CouponCreate
from core.exceptions import BadRequestException, NotFoundException
from datetime import datetime


class CouponService:
    def __init__(self, db: AsyncSession):
        self.repo = CouponRepository(db)

    async def create_coupon(self, payload: CouponCreate):
        # Check if coupon code already exists
        existing = await self.repo.get_by_code(payload.code)
        if existing:
            raise BadRequestException("Coupon code already exists")

        coupon_data = payload.model_dump()
        coupon = await self.repo.create(coupon_data)
        return coupon

    async def get_by_uid(self, uid: str):
        """Get coupon by uid"""
        coupon = await self.repo.get_by_uid(uid)
        if not coupon:
            raise NotFoundException("Coupon not found")
        return coupon

    async def get_coupon(self, coupon_id: int):
        coupon = await self.repo.get_by_id(coupon_id)
        if not coupon:
            raise NotFoundException("Coupon not found")
        return coupon

    async def get_all_coupons(self):
        return await self.repo.get_all()

    async def update_coupon(self, coupon_id: int, payload: CouponCreate):
        """Update coupon by id"""
        coupon = await self.repo.get_by_id(coupon_id)
        if not coupon:
            raise NotFoundException("Coupon not found")
        
        update_data = payload.model_dump(exclude_unset=True)
        return await self.repo.update(coupon_id, update_data)

    async def update_coupon_by_uid(self, uid: str, payload: CouponCreate):
        """Update coupon by uid"""
        coupon = await self.repo.get_by_uid(uid)
        if not coupon:
            raise NotFoundException("Coupon not found")
        
        update_data = payload.model_dump(exclude_unset=True)
        return await self.repo.update(coupon.id, update_data)

    async def delete_coupon(self, coupon_id: int):
        """Delete coupon by id"""
        coupon = await self.repo.get_by_id(coupon_id)
        if not coupon:
            raise NotFoundException("Coupon not found")
        await self.repo.delete(coupon_id)
        return {"message": "Coupon deleted successfully"}

    async def delete_coupon_by_uid(self, uid: str):
        """Delete coupon by uid"""
        coupon = await self.repo.get_by_uid(uid)
        if not coupon:
            raise NotFoundException("Coupon not found")
        await self.repo.delete(coupon.id)
        return {"message": "Coupon deleted successfully"}

    async def validate_coupon(self, code: str, user_id: int, order_amount: float):
        coupon = await self.repo.get_by_code(code.upper())
        if not coupon:
            raise NotFoundException("Invalid coupon code")
        
        # Check if coupon is active
        if not coupon.is_active:
            raise BadRequestException("Coupon is not active")
        
        # Check expiration
        try:
            expires_at = datetime.fromisoformat(coupon.expires_at.replace("Z", "+00:00"))
            if expires_at < datetime.now(expires_at.tzinfo):
                raise BadRequestException("Coupon has expired")
        except Exception:
            pass  # Skip validation if date parsing fails
        
        # Check minimum order amount
        if order_amount < float(coupon.min_order_amount):
            raise BadRequestException(f"Minimum order amount of {coupon.min_order_amount} required")
        
        # Check usage limit
        if coupon.usage_limit and coupon.usage_count >= coupon.usage_limit:
            raise BadRequestException("Coupon usage limit reached")
        
        # Check per-user limit
        user_usage = await self.repo.get_user_usage_count(coupon.id, user_id)
        if user_usage >= coupon.per_user_limit:
            raise BadRequestException("You have already used this coupon")
        
        return coupon

    async def calculate_discount(self, coupon, order_amount: float) -> float:
        discount = 0.0
        
        if coupon.type == "percentage":
            discount = (order_amount * float(coupon.value)) / 100
        elif coupon.type == "fixed":
            discount = float(coupon.value)
        elif coupon.type == "free_shipping":
            discount = 49.0  # Free shipping value
        
        # Apply max discount cap if set
        if coupon.max_discount and discount > float(coupon.max_discount):
            discount = float(coupon.max_discount)
        
        # Don't exceed order amount
        if discount > order_amount:
            discount = order_amount
        
        return round(discount, 2)