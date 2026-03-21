from sqlalchemy import select, and_
from sqlalchemy.orm import selectinload
from sqlalchemy.ext.asyncio import AsyncSession
from modules.wishlist.models import Wishlist, WishlistItem


class WishlistRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_by_uid(self, uid: str) -> Wishlist | None:
        result = await self.db.execute(
            select(Wishlist).where(Wishlist.uid == uid)
        )
        return result.scalar_one_or_none()

    async def get_wishlist_by_user(self, user_id: int) -> Wishlist | None:
        result = await self.db.execute(
            select(Wishlist).where(Wishlist.user_id == user_id)
        )
        return result.scalars().first()

    async def create_wishlist(self, user_id: int) -> Wishlist:
        wishlist = Wishlist(user_id=user_id)
        self.db.add(wishlist)
        await self.db.flush()
        return wishlist

    async def get_or_create_wishlist(self, user_id: int) -> Wishlist:
        wishlist = await self.get_wishlist_by_user(user_id)
        if not wishlist:
            wishlist = await self.create_wishlist(user_id)
        return wishlist

    async def add_item(self, wishlist_id: int, product_id: int) -> WishlistItem:
        wishlist_item = WishlistItem(
            wishlist_id=wishlist_id,
            product_id=product_id
        )
        self.db.add(wishlist_item)
        await self.db.flush()
        return wishlist_item

    async def remove_item(self, wishlist_id: int, product_id: int) -> bool:
        result = await self.db.execute(
            select(WishlistItem).where(
                and_(
                    WishlistItem.wishlist_id == wishlist_id,
                    WishlistItem.product_id == product_id
                )
            )
        )
        item = result.scalar_one_or_none()
        if item:
            await self.db.delete(item)
            await self.db.flush()
            return True
        return False

    
    async def get_wishlist_with_items(self, user_id: int):
        stmt = (
            select(Wishlist)
            .options(selectinload(Wishlist.items))
            .where(Wishlist.user_id == user_id)
        )

        result = await self.db.execute(stmt)
        return result.scalars().first()

    async def get_item_by_uid(self, uid: str) -> WishlistItem | None:
        result = await self.db.execute(
            select(WishlistItem).where(WishlistItem.uid == uid)
        )
        return result.scalar_one_or_none()