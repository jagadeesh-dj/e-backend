import json
import os
import uuid
from pathlib import Path
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from db.base import Base
from core.config import settings
from modules.users.models import User, UserRole
from modules.categories.models import Category
from modules.products.models import Product, ProductVariant, ProductImage
from modules.inventory.models import Inventory
from modules.coupons.models import Coupon
from modules.reviews.models import Review
from core.security import security_manager
from sqlalchemy import select, func

SEED_DATA_DIR = Path(__file__).parent.parent / "seed_data"


def load_json(filename: str) -> dict:
    with open(SEED_DATA_DIR / filename, "r") as f:
        return json.load(f)


async def seed_categories(session: AsyncSession, data: list):
    for item in data:
        category = Category(
            id=item["id"],
            parent_id=item.get("parent_id"),
            name=item["name"],
            slug=item["slug"],
            description=item.get("description"),
            image_url=item.get("image_url"),
            is_active=item.get("is_active", True),
            sort_order=item.get("sort_order", 0),
        )
        session.add(category)
    await session.commit()
    print(f"Seeded {len(data)} categories")


async def seed_products(session: AsyncSession, data: list):
    for item in data:
        product = Product(
            id=item["id"],
            uid=item["uid"],
            category_id=item["category_id"],
            name=item["name"],
            slug=item["slug"],
            description=item.get("description"),
            short_desc=item.get("short_desc"),
            sku=item.get("sku"),
            base_price=item["base_price"],
            sale_price=item.get("sale_price"),
            cost_price=item.get("cost_price"),
            currency=item.get("currency", "INR"),
            tax_rate=item.get("tax_rate", 18.0),
            weight_grams=item.get("weight_grams"),
            brand=item.get("brand"),
            tags=item.get("tags"),
            meta_title=item.get("meta_title"),
            meta_desc=item.get("meta_desc"),
            is_active=item.get("is_active", True),
            is_featured=item.get("is_featured", False),
            rating_avg=item.get("rating_avg", 0.0),
            rating_count=item.get("rating_count", 0),
        )
        session.add(product)
    await session.commit()
    print(f"Seeded {len(data)} products")


async def seed_product_variants(session: AsyncSession, data: list):
    for item in data:
        variant = ProductVariant(
            id=item["id"],
            product_id=item["product_id"],
            sku=item["sku"],
            attributes=item["attributes"],
            price=item["price"],
            sale_price=item.get("sale_price"),
            is_active=item.get("is_active", True),
        )
        session.add(variant)
    await session.commit()
    print(f"Seeded {len(data)} product variants")


async def seed_product_images(session: AsyncSession, data: list):
    for item in data:
        image = ProductImage(
            id=item["id"],
            product_id=item["product_id"],
            variant_id=item.get("variant_id"),
            url=item["url"],
            alt_text=item.get("alt_text"),
            is_primary=item.get("is_primary", False),
            sort_order=item.get("sort_order", 0),
        )
        session.add(image)
    await session.commit()
    print(f"Seeded {len(data)} product images")


async def seed_inventory(session: AsyncSession, data: list):
    for item in data:
        inventory = Inventory(
            id=item["id"],
            product_id=item["product_id"],
            variant_id=item.get("variant_id"),
            quantity=item["quantity"],
            reserved_qty=item.get("reserved_qty", 0),
            low_stock_alert=item.get("low_stock_alert", 10),
        )
        session.add(inventory)
    await session.commit()
    print(f"Seeded {len(data)} inventory records")


async def seed_coupons(session: AsyncSession, data: list):
    for item in data:
        coupon = Coupon(
            id=item["id"],
            code=item["code"],
            type=item["type"],
            value=item["value"],
            min_order_amount=item.get("min_order_amount", 0),
            max_discount=item.get("max_discount"),
            usage_limit=item.get("usage_limit"),
            usage_count=item.get("usage_count", 0),
            per_user_limit=item.get("per_user_limit", 1),
            is_active=item.get("is_active", True),
            starts_at=item["starts_at"],
            expires_at=item["expires_at"],
        )
        session.add(coupon)
    await session.commit()
    print(f"Seeded {len(data)} coupons")


async def seed_reviews(session: AsyncSession, data: list):
    for item in data:
        review = Review(
            id=item["id"],
            product_id=item["product_id"],
            user_id=item["user_id"],
            order_id=item.get("order_id"),
            rating=item["rating"],
            title=item.get("title"),
            body=item.get("body"),
            is_verified=item.get("is_verified", False),
            is_approved=item.get("is_approved", False),
            helpful_count=item.get("helpful_count", 0),
        )
        session.add(review)
    await session.commit()
    print(f"Seeded {len(data)} reviews")


async def seed_database():
    engine = create_async_engine(settings.DATABASE_URL, echo=False)
    
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    async_session = sessionmaker(
        engine, class_=AsyncSession, expire_on_commit=False
    )
    
    async with async_session() as session:
        try:
            result = await session.execute(
                select(func.count()).select_from(Category)
            )
            count = result.scalar_one()

            if count > 0:
                print("Database already seeded. Skipping...")
                return

            print("Starting database seeding...")
            
            await seed_superadmin(session)
            
            categories_data = load_json("categories.json")["categories"]
            await seed_categories(session, categories_data)
            
            products_data = load_json("products.json")["products"]
            await seed_products(session, products_data)
            
            variants_data = load_json("product_variants.json")["product_variants"]
            await seed_product_variants(session, variants_data)
            
            images_data = load_json("product_images.json")["product_images"]
            await seed_product_images(session, images_data)
            
            inventory_data = load_json("inventory.json")["inventory"]
            await seed_inventory(session, inventory_data)
            
            coupons_data = load_json("coupons.json")["coupons"]
            await seed_coupons(session, coupons_data)
            
            reviews_data = load_json("reviews.json")["reviews"]
            await seed_reviews(session, reviews_data)
            
            print("Database seeding completed successfully!")
            
        except Exception as e:
            await session.rollback()
            print(f"Error seeding database: {e}")
            raise
        finally:
            await engine.dispose()



async def seed_superadmin():

    engine = create_async_engine(settings.DATABASE_URL, echo=False)
    
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    async_session = sessionmaker(
        engine, class_=AsyncSession, expire_on_commit=False
    )
    
    async with async_session() as session:
        result = await session.execute(
            select(User).where(User.role == UserRole.SUPERADMIN)
        )
        existing_superadmin = result.scalar_one_or_none()
        
        if existing_superadmin:
            print("Superadmin already exists. Skipping...")
            return
        
        hashed_password = security_manager.hash_password(settings.SUPERADMIN_PASSWORD)
        
        superadmin = User(
            uid=str(uuid.uuid4()),
            email=settings.SUPERADMIN_EMAIL,
            hashed_password=hashed_password,
            first_name=settings.SUPERADMIN_FIRST_NAME,
            last_name=settings.SUPERADMIN_LAST_NAME,
            role=UserRole.SUPERADMIN,
            is_active=True,
            is_verified=True,
        )
        session.add(superadmin)
        await session.commit()
        print(f"Seeded superadmin: {settings.SUPERADMIN_EMAIL}")

if __name__ == "__main__":
    import asyncio
    asyncio.run(seed_database())
