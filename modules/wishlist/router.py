from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession
from db.session import get_db
from modules.wishlist.service import WishlistService
from modules.wishlist.schemas import WishlistItemCreate, WishlistOut
from dependencies import get_current_user

router = APIRouter(prefix="/wishlist", tags=["Wishlist"])


@router.get("/", response_model=WishlistOut)
async def get_wishlist(
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    return await WishlistService(db).get_wishlist(current_user.id)


@router.post("/{product_id}", status_code=status.HTTP_201_CREATED)
async def add_to_wishlist(
    product_id: int,
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    return await WishlistService(db).add_item(current_user.id, product_id)


@router.post("/uid/{product_uid}", status_code=status.HTTP_201_CREATED)
async def add_to_wishlist_by_uid(
    product_uid: str,
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    return await WishlistService(db).add_item(current_user.id, product_uid=product_uid)


@router.delete("/{product_id}", status_code=status.HTTP_204_NO_CONTENT)
async def remove_from_wishlist(
    product_id: int,
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    await WishlistService(db).remove_item(current_user.id, product_id=product_id)


@router.delete("/uid/{product_uid}", status_code=status.HTTP_204_NO_CONTENT)
async def remove_from_wishlist_by_uid(
    product_uid: str,
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    await WishlistService(db).remove_item(current_user.id, product_uid=product_uid)