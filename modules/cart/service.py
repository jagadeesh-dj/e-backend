from sqlalchemy.ext.asyncio import AsyncSession
from modules.cart.repository import CartRepository
from modules.products.repository import ProductRepository
from modules.inventory.repository import InventoryRepository
from core.exceptions import BadRequestException, NotFoundException
from core.config import settings
from pathlib import Path
import base64
import uuid


class CartService:
    def __init__(self, db: AsyncSession):
        self.cart_repo = CartRepository(db)
        self.product_repo = ProductRepository(db)
        self.inventory_repo = InventoryRepository(db)

    async def _get_product_stock(self, product_id: int, variant_id: int = None) -> tuple[int, bool]:
        """Get stock quantity and in_stock status for a product"""
        available = await self.inventory_repo.get_available_qty(product_id, variant_id)
        return available, available > 0

    async def _build_product_card(self, product) -> dict:
        """Build a product card dict with real-time stock data"""
        stock, is_in_stock = await self._get_product_stock(product.id)
        return {
            "id": product.id,
            "name": product.name,
            "slug": product.slug,
            "short_desc": product.short_desc,
            "sku": product.sku,
            "base_price": float(product.base_price) if product.base_price else 0.0,
            "sale_price": float(product.sale_price) if product.sale_price else None,
            "currency": product.currency,
            "brand": product.brand,
            "is_active": product.is_active,
            "rating_avg": float(product.rating_avg) if product.rating_avg else 0.0,
            "rating_count": product.rating_count or 0,
            "images": [{"url": img.url, "alt_text": img.alt_text, "is_primary": img.is_primary, "sort_order": img.sort_order} for img in product.images],
            "stock": stock,
            "is_in_stock": is_in_stock,
        }

    def _store_base64_image(self, image_base64: str, subdir: str) -> str:
        data = image_base64.strip()
        if "," in data:
            data = data.split(",", 1)[1]

        try:
            image_bytes = base64.b64decode(data)
        except Exception as e:
            raise BadRequestException("Invalid base64 image") from e

        if len(image_bytes) > settings.MAX_FILE_SIZE:
            max_mb = settings.MAX_FILE_SIZE // (1024 * 1024)
            raise BadRequestException(f"Image too large. Maximum size is {max_mb}MB")

        upload_dir = Path(settings.UPLOAD_DIR) / subdir
        upload_dir.mkdir(parents=True, exist_ok=True)

        filename = f"{uuid.uuid4()}.png"
        file_path = upload_dir / filename
        with open(file_path, "wb") as f:
            f.write(image_bytes)

        return f"/uploads/{subdir}/{filename}"

    async def _normalize_customization(self, product_id: int, customization: dict) -> dict:
        data = dict(customization)

        brand_image_id = data.get("brand_image_id")
        image_base64 = data.get("image_base64") or data.get("upload_image_base64")
        image_url = data.get("image_url") or data.get("upload_image_url")

        if brand_image_id and (image_base64 or image_url):
            raise BadRequestException("Provide either brand_image_id or image_base64/image_url, not both")

        if brand_image_id:
            image = await self.product_repo.get_image_by_id(int(brand_image_id))
            if not image or image.product_id != product_id:
                raise BadRequestException("Invalid brand image for this product")
            data.setdefault("source", "brand")
            data.setdefault("brand_image_url", image.url)

        if image_base64:
            stored_url = self._store_base64_image(image_base64, subdir="custom_designs")
            data.setdefault("source", "upload")
            data["image_url"] = stored_url
            data.pop("image_base64", None)
            data.pop("upload_image_base64", None)

        if image_url and isinstance(image_url, str) and image_url.startswith("uploads/"):
            # Normalize file-path-like values to the public StaticFiles URL.
            data["image_url"] = f"/{image_url}"

        return data

    async def get_or_create_cart(self, user_id: int | None = None, session_id: str | None = None):
        if user_id:
            cart = await self.cart_repo.get_cart_by_user(user_id)
        elif session_id:
            cart = await self.cart_repo.get_cart_by_session(session_id)
        else:
            cart = None

        if not cart:
            cart = await self.cart_repo.create_cart(user_id, session_id)
        return cart

    async def get_by_uid(self, uid: str):
        """Get cart by uid"""
        cart = await self.cart_repo.get_by_uid(uid)
        if not cart:
            raise NotFoundException("Cart not found")
        return await self.get_cart_summary_by_uid(uid)

    async def get_cart_summary_by_uid(self, uid: str):
        """Get cart summary by uid"""
        cart = await self.cart_repo.get_by_uid(uid)
        if not cart:
            return {"cart_id": None, "items": [], "item_count": 0, "subtotal": 0.0}

        items = []
        subtotal = 0.0
        item_count = 0

        for item in cart.items:
            unit_price = float(item.unit_price)
            subtotal += unit_price * item.quantity
            item_count += item.quantity

            # Fetch fresh product data with relations
            product = await self.product_repo.get_by_id_with_relations(item.product_id)
            product_card = None
            if product and product.is_active and not product.deleted_at:
                product_card = await self._build_product_card(product)

            items.append({
                "id": item.id,
                "uid": item.uid,
                "cart_id": item.cart_id,
                "product_id": item.product_id,
                "product_uid": product.uid if product else None,
                "variant_id": item.variant_id,
                "quantity": item.quantity,
                "unit_price": unit_price,
                "customization": item.customization.data if item.customization else None,
                "created_at": item.created_at,
                "product": product_card,
            })

        return {
            "cart_id": cart.id,
            "items": items,
            "item_count": item_count,
            "subtotal": round(subtotal, 2),
        }

    async def add_item(
        self,
        user_id: int | None,
        session_id: str | None,
        product_id: int | None = None,
        product_uid: str | None = None,
        quantity: int = 1,
        variant_id: int | None = None,
        variant_uid: str | None = None,
        customization: dict | None = None,
    ):
        # Get product details - support both product_id and product_uid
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

        # Create/get cart
        cart = await self.get_or_create_cart(user_id, session_id)

        # Handle variant - support both variant_id and variant_uid
        if variant_uid:
            variant = await self.product_repo.get_variant_by_uid(variant_uid)
            if variant:
                variant_id = variant.id
        elif variant_id is not None:
            variant = await self.product_repo.get_variant_by_id(variant_id)
        else:
            variant = None
            
        if variant_id is not None:
            if not variant or variant.product_id != product_id:
                raise BadRequestException("Invalid variant for this product")

        price = float((variant.sale_price if variant else None) or (variant.price if variant else None) or product.sale_price or product.base_price)

        customization_data = None
        if customization:
            customization_data = await self._normalize_customization(product_id, customization)

        if customization_data:
            # Custom items should not be merged automatically.
            await self.cart_repo.add_item_with_customization(
                cart.id, product_id, variant_id, quantity, price, customization_data
            )
        else:
            # Check if item already exists in cart (no customization)
            existing_item = await self.cart_repo.get_item(cart.id, product_id, variant_id)
            if existing_item:
                new_qty = existing_item.quantity + quantity
                # Would check inventory here in a full implementation
                await self.cart_repo.update_item_quantity(existing_item.id, new_qty)
            else:
                await self.cart_repo.add_item_with_customization(
                    cart.id, product_id, variant_id, quantity, price, None
                )

        return await self.get_cart_summary(user_id, session_id)

    async def get_cart_summary(self, user_id: int | None = None, session_id: str | None = None):
        if user_id:
            cart = await self.cart_repo.get_cart_with_items(user_id)
        elif session_id:
            cart = await self.cart_repo.get_cart_with_items_by_session(session_id)
        else:
            return {"cart_id": None, "items": [], "item_count": 0, "subtotal": 0.0}

        if not cart:
            return {"cart_id": None, "items": [], "item_count": 0, "subtotal": 0.0}

        items = []
        subtotal = 0.0
        item_count = 0

        for item in cart.items:
            unit_price = float(item.unit_price)
            subtotal += unit_price * item.quantity
            item_count += item.quantity
            
            # Fetch fresh product data with relations
            product = await self.product_repo.get_by_id_with_relations(item.product_id)
            product_card = None
            if product and product.is_active and not product.deleted_at:
                product_card = await self._build_product_card(product)
            
            items.append({
                "id": item.id,
                "uid": item.uid,
                "cart_id": item.cart_id,
                "product_id": item.product_id,
                "variant_id": item.variant_id,
                "quantity": item.quantity,
                "unit_price": unit_price,
                "customization": item.customization.data if item.customization else None,
                "created_at": item.created_at,
                "product": product_card,
            })

        return {
            "cart_id": cart.id,
            "items": items,
            "item_count": item_count,
            "subtotal": round(subtotal, 2),
        }

    async def remove_item(self, user_id: int | None, session_id: str | None, item_id: int):
        cart = None
        if user_id:
            cart = await self.cart_repo.get_cart_by_user(user_id)
        elif session_id:
            cart = await self.cart_repo.get_cart_by_session(session_id)

        if not cart:
            raise NotFoundException("Cart not found")

        item = await self.cart_repo.get_item_by_id(item_id)
        if not item or item.cart_id != cart.id:
            raise NotFoundException("Cart item not found")

        await self.cart_repo.delete_item(item_id)

    async def remove_item_by_uid(self, user_id: int | None, session_id: str | None, item_uid: str):
        cart = None
        if user_id:
            cart = await self.cart_repo.get_cart_by_user(user_id)
        elif session_id:
            cart = await self.cart_repo.get_cart_by_session(session_id)

        if not cart:
            raise NotFoundException("Cart not found")

        item = await self.cart_repo.get_item_by_uid(item_uid)
        if not item or item.cart_id != cart.id:
            raise NotFoundException("Cart item not found")

        await self.cart_repo.delete_item(item.id)

    async def update_item_quantity(self, user_id: int | None, session_id: str | None, item_uid: str, quantity: int):
        if quantity <= 0:
            raise BadRequestException("Quantity must be greater than 0")

        cart = None
        if user_id:
            cart = await self.cart_repo.get_cart_by_user(user_id)
        elif session_id:
            cart = await self.cart_repo.get_cart_by_session(session_id)

        if not cart:
            raise NotFoundException("Cart not found")

        item = await self.cart_repo.get_item_by_uid(item_uid)
        if not item or item.cart_id != cart.id:
            raise NotFoundException("Cart item not found")

        updated = await self.cart_repo.update_item_quantity(item.id, quantity)
        if not updated:
            raise NotFoundException("Cart item not found")

        return await self.get_cart_summary(user_id, session_id)

    async def clear_cart(self, user_id: int | None, session_id: str | None):
        cart = None
        if user_id:
            cart = await self.cart_repo.get_cart_by_user(user_id)
        elif session_id:
            cart = await self.cart_repo.get_cart_by_session(session_id)

        if not cart:
            raise NotFoundException("Cart not found")

        await self.cart_repo.clear_cart(cart.id)
