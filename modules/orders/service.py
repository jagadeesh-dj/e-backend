from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from modules.orders.repository import OrderRepository
from modules.cart.repository import CartRepository
from modules.users.repository import UserRepository
from modules.users.models import Address
from modules.products.repository import ProductRepository
from modules.orders.schemas import OrderCreate, OrderOut, CancelOrderRequest
from core.exceptions import BadRequestException, NotFoundException
from datetime import datetime
import uuid


class OrderService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.order_repo = OrderRepository(db)
        self.cart_repo = CartRepository(db)
        self.user_repo = UserRepository(db)
        self.product_repo = ProductRepository(db)


    async def place_order(self, user_id: int, payload: OrderCreate) -> OrderOut:
        # 1. Get cart with items
        cart = await self.cart_repo.get_cart_with_items(user_id)
        if not cart or not cart.items:
            raise BadRequestException("Cart is empty")

        # 2. Validate address (fetch from database)
        shipping_address = {}
        if payload.address_id:
            result = await self.db.execute(select(Address).where(Address.id == payload.address_id))
            address = result.scalar_one_or_none()
            if not address or address.user_id != user_id:
                raise BadRequestException("Shipping address not found or does not belong to user")
            
            # Get user's name from the user table (address only has user_id)
            user = await self.user_repo.get_by_id(user_id)
            if not user:
                raise BadRequestException("User not found")
                
            shipping_address = {
                "address_id": address.id,
                "full_name": f"{user.first_name} {user.last_name}".strip(),
                "first_name": user.first_name,
                "last_name": user.last_name,
                "phone": address.phone,
                "address_line1": address.address_line1,
                "address_line2": address.address_line2 or "",
                "city": address.city,
                "state": address.state,
                "postal_code": address.postal_code,
                "country": address.country or "IN",
            }
        
        # 3. Calculate totals
        subtotal = sum(float(item.unit_price) * item.quantity for item in cart.items)
        shipping = self._calc_shipping(subtotal)
        tax = round(subtotal * 0.18, 2)  # 18% tax
        total = round(subtotal + shipping + tax, 2)

        # 4. Create order number
        order_number = f"ORD-{datetime.now().year}-{uuid.uuid4().hex[:6].upper()}"

        # 5. Prepare order items data
        items_data = []
        customization_ids = []  # Track customization IDs for snapshot creation
        for item in cart.items:
            product = await self.product_repo.get_by_id(item.product_id)
            if not product:
                raise BadRequestException("Product not found")

            variant_snapshot = None
            if item.variant_id is not None:
                variant = await self.product_repo.get_variant_by_id(item.variant_id)
                if variant and variant.product_id == item.product_id:
                    variant_snapshot = variant.attributes

            customization_snapshot = item.customization.data if item.customization else None
            variant_attrs = None
            if variant_snapshot is not None or customization_snapshot is not None:
                variant_attrs = {
                    "variant": variant_snapshot,
                    "customization": customization_snapshot,
                }

            # Extract customization_id for OrderCustomization snapshot creation
            cust_id = None
            if customization_snapshot and isinstance(customization_snapshot, dict):
                cust_id = customization_snapshot.get("customization_id")

            items_data.append({
                "product_id": item.product_id,
                "variant_id": item.variant_id,
                "product_name": product.name,
                "variant_attrs": variant_attrs,
                "customization_data": customization_snapshot,
                "quantity": item.quantity,
                "unit_price": float(item.unit_price),
                "tax_rate": 18.0,
                "total_price": float(item.unit_price) * item.quantity,
            })
            customization_ids.append(cust_id)

        # 6. Create order
        order = await self.order_repo.create_order(
            user_id=user_id,
            order_number=order_number,
            items_data=items_data,
            shipping_address=shipping_address,
            subtotal=subtotal,
            discount=0,
            shipping=shipping,
            tax=tax,
            total=total,
        )

        # 7. Clear cart
        await self.cart_repo.clear_cart(cart.id)

        return OrderOut.model_validate(order)

    async def get_user_orders(self, user_id: int, page: int = 1, page_size: int = 20):
        orders, total = await self.order_repo.get_by_user(user_id, page, page_size)
        # Build orders with product details
        orders_with_products = []
        for order in orders:
            order_dict = await self._build_order_with_products(order)
            orders_with_products.append(order_dict)
        return orders_with_products, total

    async def get_order_by_number(self, order_number: str, user_id: int):
        order = await self.order_repo.get_by_order_number(order_number)
        if not order:
            raise NotFoundException("Order not found")
        if order.user_id != user_id:
            raise BadRequestException("Order does not belong to user")
        return OrderOut.model_validate(order)

    async def _build_order_with_products(self, order) -> dict:
        """Build order dict with product details for each item"""
        order_dict = {
            "id": order.id,
            "order_number": order.order_number,
            "user_id": order.user_id,
            "status": order.status,
            "payment_status": order.payment_status,
            "shipping_address": order.shipping_address,
            "subtotal": float(order.subtotal) if order.subtotal else 0.0,
            "discount_amount": float(order.discount_amount) if order.discount_amount else 0.0,
            "shipping_charge": float(order.shipping_charge) if order.shipping_charge else 0.0,
            "tax_amount": float(order.tax_amount) if order.tax_amount else 0.0,
            "total_amount": float(order.total_amount) if order.total_amount else 0.0,
            "currency": order.currency,
            "created_at": order.created_at,
            "updated_at": order.updated_at,
            "items": [],
            "tracking": [t for t in order.tracking] if order.tracking else []
        }
        
        # Load product details for each item
        for item in order.items:
            product = await self.product_repo.get_by_id_with_relations(item.product_id) if item.product_id else None
            item_dict = {
                "id": item.id,
                "order_id": item.order_id,
                "product_id": item.product_id,
                "variant_id": item.variant_id,
                "product_name": item.product_name,
                "variant_attrs": item.variant_attrs,
                "quantity": item.quantity,
                "unit_price": float(item.unit_price) if item.unit_price else 0.0,
                "tax_rate": float(item.tax_rate) if item.tax_rate else 0.0,
                "total_price": float(item.total_price) if item.total_price else 0.0,
                "customization_data": item.customization_data.data if item.customization_data else None,
                "product": {
                    "id": product.id,
                    "name": product.name,
                    "images": [{"url": img.url, "alt_text": img.alt_text, "is_primary": img.is_primary, "sort_order": img.sort_order} for img in product.images]
                } if product else None
            }
            order_dict["items"].append(item_dict)
        
        return order_dict

    async def cancel_order(self, order_id: int, user_id: int, payload: CancelOrderRequest):
        order = await self.order_repo.get_by_id(order_id)
        if not order:
            raise NotFoundException("Order not found")
        if order.user_id != user_id:
            raise BadRequestException("Order does not belong to user")
        if order.status not in ("pending", "confirmed"):
            raise BadRequestException("Order cannot be cancelled at this stage")

        await self.order_repo.update_status(order_id, "cancelled")
        
        # Add tracking entry
        await self.order_repo.add_tracking(
            order_id,
            status="Order cancelled",
            description=payload.reason,
        )

        return {"message": "Order cancelled successfully"}

    async def get_order_tracking(self, order_number: str, user_id: int):
        order = await self.order_repo.get_by_order_number(order_number)
        if not order:
            raise NotFoundException("Order not found")
        if order.user_id != user_id:
            raise BadRequestException("Order does not belong to user")
        
        # Would return tracking information
        return {"order_id": order.id, "status": order.status}

    def _calc_shipping(self, subtotal: float) -> float:
        return 0.0 if subtotal >= 499 else 49.0
