from sqlalchemy import select, and_, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from modules.orders.models import Order, OrderItem, OrderTracking
from modules.orders.schemas import OrderCreate
import uuid


class OrderRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_by_id(self, order_id: int) -> Order | None:
        result = await self.db.execute(
            select(Order)
            .options(
                selectinload(Order.items),
                selectinload(Order.tracking),
            )
            .where(Order.id == order_id)
        )
        return result.scalar_one_or_none()

    async def get_by_order_number(self, order_number: str) -> Order | None:
        result = await self.db.execute(
            select(Order)
            .options(
                selectinload(Order.items),
                selectinload(Order.tracking),
            )
            .where(Order.order_number == order_number)
        )
        return result.scalar_one_or_none()

    async def get_by_user(self, user_id: int, page: int = 1, page_size: int = 20) -> tuple[list[Order], int]:
        offset = (page - 1) * page_size
        
        # Get total count
        count_query = select(func.count()).select_from(Order).where(Order.user_id == user_id)
        total = (await self.db.execute(count_query)).scalar()
        
        # Get orders
        query = (
            select(Order)
            .options(
                selectinload(Order.items),
                selectinload(Order.tracking),
            )
            .where(Order.user_id == user_id)
            .order_by(Order.created_at.desc())
            .offset(offset)
            .limit(page_size)
        )
        result = await self.db.execute(query)
        orders = result.scalars().all()
        
        return list(orders), total

    async def create_order(
        self,
        user_id: int,
        order_number: str,
        items_data: list[dict],
        shipping_address: dict,
        subtotal: float,
        discount: float = 0,
        shipping: float = 0,
        tax: float = 0,
        total: float = 0,
        coupon_id: int | None = None,
    ) -> Order:
        # Create order
        order = Order(
            order_number=order_number,
            user_id=user_id,
            shipping_address=shipping_address,
            subtotal=subtotal,
            discount_amount=discount,
            shipping_charge=shipping,
            tax_amount=tax,
            total_amount=total,
            coupon_id=coupon_id,
        )
        self.db.add(order)
        await self.db.flush()
        
        # Create order items
        for item_data in items_data:
            order_item = OrderItem(
                order_id=order.id,
                product_id=item_data["product_id"],
                variant_id=item_data.get("variant_id"),
                product_name=item_data["product_name"],
                variant_attrs=item_data.get("variant_attrs"),
                customization_data=item_data.get("customization_data"),
                quantity=item_data["quantity"],
                unit_price=item_data["unit_price"],
                tax_rate=item_data.get("tax_rate", 0),
                total_price=item_data["total_price"],
            )
            self.db.add(order_item)
        
        # Add initial tracking
        tracking = OrderTracking(
            order_id=order.id,
            status="Order placed",
            description="Your order has been placed successfully",
        )
        self.db.add(tracking)
        
        await self.db.flush()

        # Return the order with relationships loaded
        return await self.get_by_id(order.id)

    async def update_status(self, order_id: int, status: str) -> Order | None:
        order = await self.get_by_id(order_id)
        if order:
            order.status = status
            await self.db.flush()
        return order

    async def update_payment_status(self, order_id: int, payment_status: str) -> Order | None:
        order = await self.get_by_id(order_id)
        if order:
            order.payment_status = payment_status
            await self.db.flush()
        return order

    async def add_tracking(self, order_id: int, status: str, description: str = None, location: str = None) -> OrderTracking:
        tracking = OrderTracking(
            order_id=order_id,
            status=status,
            description=description,
            location=location,
        )
        self.db.add(tracking)
        await self.db.flush()
        return tracking

    async def get_delivered_order_with_product(self, user_id: int, product_id: int):
        # Get delivered orders that contain a specific product
        result = await self.db.execute(
            select(Order).where(
                and_(
                    Order.user_id == user_id,
                    Order.status == "delivered"
                )
            )
        )
        return result.scalars().all()
