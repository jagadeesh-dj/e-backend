from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from db.session import get_db
from modules.coupons.service import CouponService
from modules.coupons.schemas import CouponCreate, CouponOut, ApplyCouponRequest
from dependencies import get_current_admin, get_current_user
from typing import List

router = APIRouter(prefix="/coupons", tags=["Coupons"])


@router.get("/", response_model=List[CouponOut])
async def list_coupons(
    current_user=Depends(get_current_admin),
    db: AsyncSession = Depends(get_db)
):
    return await CouponService(db).get_all_coupons()


@router.post("/", response_model=CouponOut, status_code=201)
async def create_coupon(
    payload: CouponCreate,
    current_user=Depends(get_current_admin),
    db: AsyncSession = Depends(get_db)
):
    return await CouponService(db).create_coupon(payload)


@router.get("/{coupon_id}", response_model=CouponOut)
async def get_coupon(
    coupon_id: int,
    current_user=Depends(get_current_admin),
    db: AsyncSession = Depends(get_db)
):
    return await CouponService(db).get_coupon(coupon_id)


@router.get("/uid/{uid}", response_model=CouponOut)
async def get_coupon_by_uid(
    uid: str,
    current_user=Depends(get_current_admin),
    db: AsyncSession = Depends(get_db)
):
    return await CouponService(db).get_by_uid(uid)


@router.post("/validate")
async def validate_coupon(
    payload: ApplyCouponRequest,
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    # Would typically get order amount from cart
    order_amount = 0.0
    coupon = await CouponService(db).validate_coupon(payload.code, current_user.id, order_amount)
    discount = await CouponService(db).calculate_discount(coupon, order_amount)
    
    return {
        "valid": True,
        "coupon": coupon,
        "discount": discount
    }