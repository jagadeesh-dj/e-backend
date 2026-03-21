from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from sqlalchemy import select
from modules.wishlist.repository import WishlistRepository
from modules.products.repository import ProductRepository
from modules.wishlist.models import Wishlist, WishlistItem
from core.exceptions import NotFoundException, BadRequestException


class WishlistService:
    def __init__(self, db: AsyncSession):
        self.wishlist_repo = WishlistRepository(db)
        self.product_repo = ProductRepository(db)
        self.db = db

    async def get_wishlist(self, user_id: int):
        wishlist = await self.wishlist_repo.get_wishlist_with_items(user_id)
        if not wishlist:
            wishlist = await self.wishlist_repo.create_wishlist(user_id)
            # Load the items relationship for newly created wishlist
            stmt = (
                select(Wishlist)
                .options(selectinload(Wishlist.items).selectinload(WishlistItem.product))
                .where(Wishlist.id == wishlist.id)
            )
            result = await self.db.execute(stmt)
            wishlist = result.scalars().first()
        else:
            # Reload with product data
            stmt = (
                select(Wishlist)
                .options(selectinload(Wishlist.items).selectinload(WishlistItem.product))
                .where(Wishlist.id == wishlist.id)
            )
            result = await self.db.execute(stmt)
            wishlist = result.scalars().first()
        
        return wishlist

    async def get_wishlist_by_uid(self, uid: str):
        """Get wishlist by uid"""
        wishlist = await self.wishlist_repo.get_by_uid(uid)
        if not wishlist:
            raise NotFoundException("Wishlist not found")
        return wishlist

    async def add_item(self, user_id: int, product_id: int | None = None, product_uid: str | None = None):
        # Check if product exists - support both product_id and product_uid
        if product_uid:
            product = await self.product_repo.get_by_uid(product_uid)
            if product:
                product_id = product.id
        elif product_id:
            product = await self.product_repo.get_by_id(product_id)
        else:
            product = None
            
        if not product:
            raise NotFoundException("Product not found")

        # Get or create wishlist
        wishlist = await self.wishlist_repo.get_or_create_wishlist(user_id)

        # Add item to wishlist
        wishlist_item = await self.wishlist_repo.add_item(wishlist.id, product_id)
        return wishlist_item

    async def remove_item(self, user_id: int, product_id: int | None = None, product_uid: str | None = None):
        wishlist = await self.wishlist_repo.get_wishlist_by_user(user_id)
        if not wishlist:
            raise NotFoundException("Wishlist not found")

        # Support both product_id and product_uid
        if product_uid:
            product = await self.product_repo.get_by_uid(product_uid)
            if product:
                product_id = product.id
                
        if not product_id:
            raise NotFoundException("Product not found")

        result = await self.wishlist_repo.remove_item(wishlist.id, product_id)
        if not result:
            raise NotFoundException("Item not found in wishlist")
        return {"message": "Item removed from wishlist"}

    async def get_wishlist_items(self, user_id: int):
        wishlist = await self.wishlist_repo.get_wishlist_with_items(user_id)
        if not wishlist:
            wishlist = await self.wishlist_repo.create_wishlist(user_id)
            # Load the items relationship for newly created wishlist
            stmt = (
                select(Wishlist)
                .options(selectinload(Wishlist.items))
                .where(Wishlist.id == wishlist.id)
            )
            result = await self.db.execute(stmt)
            wishlist = result.scalars().first()
        return wishlist