from sqlalchemy import select, and_
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from modules.cart.models import Cart, CartItem
from modules.cart.models import CartItemCustomization


class CartRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_by_uid(self, uid: str) -> Cart | None:
        result = await self.db.execute(
            select(Cart).where(Cart.uid == uid)
        )
        return result.scalar_one_or_none()

    async def get_cart_by_user(self, user_id: int) -> Cart | None:
        result = await self.db.execute(
            select(Cart).where(Cart.user_id == user_id)
        )
        return result.scalar_one_or_none()

    async def get_cart_by_session(self, session_id: str) -> Cart | None:
        result = await self.db.execute(
            select(Cart).where(Cart.session_id == session_id)
        )
        return result.scalar_one_or_none()

    async def create_cart(self, user_id: int | None = None, session_id: str | None = None) -> Cart:
        cart = Cart(
            user_id=user_id,
            session_id=session_id
        )
        self.db.add(cart)
        await self.db.flush()
        return cart

    async def get_item(self, cart_id: int, product_id: int, variant_id: int | None) -> CartItem | None:
        result = await self.db.execute(
            select(CartItem).where(
                and_(
                    CartItem.cart_id == cart_id,
                    CartItem.product_id == product_id,
                    CartItem.variant_id == variant_id
                )
            )
        )
        return result.scalar_one_or_none()

    async def add_item(self, cart_id: int, product_id: int, variant_id: int | None, quantity: int, unit_price: float) -> CartItem:
        cart_item = CartItem(
            cart_id=cart_id,
            product_id=product_id,
            variant_id=variant_id,
            quantity=quantity,
            unit_price=unit_price
        )
        self.db.add(cart_item)
        await self.db.flush()
        return cart_item

    async def add_item_with_customization(
        self,
        cart_id: int,
        product_id: int,
        variant_id: int | None,
        quantity: int,
        unit_price: float,
        customization_data: dict | None = None,
    ) -> CartItem:
        cart_item = CartItem(
            cart_id=cart_id,
            product_id=product_id,
            variant_id=variant_id,
            quantity=quantity,
            unit_price=unit_price,
        )
        self.db.add(cart_item)
        await self.db.flush()

        if customization_data:
            customization = CartItemCustomization(
                cart_item_id=cart_item.id,
                data=customization_data,
            )
            self.db.add(customization)
            await self.db.flush()

        await self.db.refresh(cart_item)
        return cart_item

    async def get_item_by_id(self, item_id: int) -> CartItem | None:
        result = await self.db.execute(
            select(CartItem)
            .options(selectinload(CartItem.customization))
            .where(CartItem.id == item_id)
        )
        return result.scalar_one_or_none()

    async def get_item_by_uid(self, uid: str) -> CartItem | None:
        result = await self.db.execute(
            select(CartItem)
            .options(selectinload(CartItem.customization))
            .where(CartItem.uid == uid)
        )
        return result.scalar_one_or_none()

    async def update_item_quantity(self, item_id: int, quantity: int) -> CartItem | None:
        item = await self.get_item_by_id(item_id)
        if not item:
            return None
        item.quantity = quantity
        await self.db.flush()
        return item

    async def get_cart_with_items(self, user_id: int) -> Cart | None:
        result = await self.db.execute(
            select(Cart)
            .options(
                selectinload(Cart.items).selectinload(CartItem.customization),
            )
            .where(Cart.user_id == user_id)
        )
        return result.scalar_one_or_none()

    async def get_cart_with_items_by_session(self, session_id: str) -> Cart | None:
        result = await self.db.execute(
            select(Cart)
            .options(
                selectinload(Cart.items).selectinload(CartItem.customization),
            )
            .where(Cart.session_id == session_id)
        )
        return result.scalar_one_or_none()

    async def clear_cart(self, cart_id: int) -> None:
        result = await self.db.execute(select(CartItem).where(CartItem.cart_id == cart_id))
        items = list(result.scalars().all())
        for item in items:
            await self.db.delete(item)
        await self.db.flush()

    async def delete_item(self, item_id: int) -> bool:
        item = await self.get_item_by_id(item_id)
        if not item:
            return False
        await self.db.delete(item)
        await self.db.flush()
        return True

    async def get_customization_by_uid(self, uid: str) -> CartItemCustomization | None:
        result = await self.db.execute(
            select(CartItemCustomization).where(CartItemCustomization.uid == uid)
        )
        return result.scalar_one_or_none()
