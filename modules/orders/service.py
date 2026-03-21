from __future__ import annotations
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional
from core.exceptions import NotFoundException, BadRequestException
from modules.orders.repository import OrderRepository
from modules.orders.schemas import OrderCreate, OrderOut, OrderListOut, OrderStatusUpdate
from modules.orders.models import OrderStatus
from modules.products.repository import ProductRepository
from modules.inventory.repository import InventoryRepository
from utils.pagination import PaginationParams

class OrderService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.repo = OrderRepository(db)
        self.product_repo = ProductRepository(db)
        self.inventory_repo = InventoryRepository(db)

    async def create_order(self, user_id: int, payload: OrderCreate) -> OrderOut:
        items_data = []
        subtotal = 0.0

        for item in payload.items:
            product = await self.product_repo.get_by_id(item.product_id)
            if not product or not product.is_active:
                raise NotFoundException(f"Product {item.product_id} not found or inactive")

            available = await self.inventory_repo.get_available_qty(item.product_id, item.variant_id)
            if available < item.quantity:
                raise BadRequestException(f"Insufficient stock for '{product.name}'")

            price = float(product.sale_price or product.base_price)
            total_price = price * item.quantity
            subtotal += total_price

            variant_name = None
            if item.variant_id:
                variant = await self.product_repo.get_variant_by_id(item.variant_id)
                variant_name = variant.name if variant else None

            primary_img = next((img.url for img in product.images if img.is_primary), None)

            items_data.append({
                "product_id": item.product_id,
                "variant_id": item.variant_id,
                "product_name": product.name,
                "product_sku": product.sku,
                "variant_name": variant_name,
                "image_url": primary_img,
                "quantity": item.quantity,
                "unit_price": float(product.base_price),
                "sale_price": float(product.sale_price) if product.sale_price else None,
                "total_price": total_price,
                "tax_rate": float(product.tax_rate),
                "is_customized": item.is_customized,
            })

        order_data = payload.model_dump(exclude={"items", "coupon_code"})
        order_data["user_id"] = user_id
        order_data["subtotal"] = subtotal
        order_data["total_amount"] = subtotal  # shipping/tax added later
        order_data["status"] = OrderStatus.PENDING

        order = await self.repo.create(order_data, items_data)
        return OrderOut.model_validate(order)

    async def get_order(self, order_id: int) -> OrderOut:
        order = await self.repo.get_by_id(order_id)
        if not order:
            raise NotFoundException("Order not found")
        return OrderOut.model_validate(order)

    async def get_user_orders(self, user_id: int, pagination: PaginationParams,
                               status: Optional[OrderStatus] = None) -> OrderListOut:
        orders, total = await self.repo.get_user_orders(user_id, pagination, status)
        total_pages = (total + pagination.page_size - 1) // pagination.page_size
        return OrderListOut(
            items=[OrderOut.model_validate(o) for o in orders],
            total=total, page=pagination.page, page_size=pagination.page_size,
            total_pages=total_pages, has_next=pagination.page < total_pages,
            has_prev=pagination.page > 1,
        )

    async def get_all_orders(self, pagination: PaginationParams,
                              status: Optional[OrderStatus] = None,
                              user_id: Optional[int] = None) -> OrderListOut:
        orders, total = await self.repo.get_all_orders(pagination, status, user_id)
        total_pages = (total + pagination.page_size - 1) // pagination.page_size
        return OrderListOut(
            items=[OrderOut.model_validate(o) for o in orders],
            total=total, page=pagination.page, page_size=pagination.page_size,
            total_pages=total_pages, has_next=pagination.page < total_pages,
            has_prev=pagination.page > 1,
        )

    async def update_status(self, order_id: int, payload: OrderStatusUpdate) -> OrderOut:
        order = await self.repo.update_status(order_id, payload.status, payload.message)
        if not order:
            raise NotFoundException("Order not found")
        return OrderOut.model_validate(order)

    async def cancel_order(self, order_id: int, user_id: int) -> OrderOut:
        order = await self.repo.get_by_id(order_id)
        if not order or order.user_id != user_id:
            raise NotFoundException("Order not found")
        if order.status not in (OrderStatus.PENDING, OrderStatus.CONFIRMED):
            raise BadRequestException("Order cannot be cancelled at this stage")
        order = await self.repo.update_status(order_id, OrderStatus.CANCELLED, "Cancelled by customer")
        return OrderOut.model_validate(order)
