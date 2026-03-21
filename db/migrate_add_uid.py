"""
Migration script to add uid columns to all existing tables.

This script adds a 5-character alphanumeric uid column to all models that have the UidMixin.
For existing records, it generates unique uid values.

Usage:
    python migrate_add_uid.py
"""

import asyncio
import random
import string
from sqlalchemy import inspect, text
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from db.base import Base
from core.config import settings
from sqlalchemy import select

# Import all models to ensure they're registered with Base.metadata
from modules.users.models import User, Address
from modules.categories.models import Category
from modules.products.models import (
    Product, ProductVariant, ProductImage, ProductAttribute,
    ProductAttributeValue, ProductAttributeAssignment, ProductTag,
    RelatedProduct, Brand
)
from modules.orders.models import Order, OrderItem, OrderTracking
from modules.cart.models import Cart, CartItem, CartItemCustomization
from modules.inventory.models import Inventory, StockMovement
from modules.payments.models import Payment, Refund
from modules.coupons.models import Coupon, CouponUsage
from modules.reviews.models import Review, ReviewImage
from modules.wishlist.models import Wishlist, WishlistItem
from modules.returns.models import ReturnRequest, ReturnItem
from modules.shipping.models import ShippingZone, ShippingMethod, ShippingRate
from modules.taxes.models import TaxZone, TaxRate
from modules.cms.models import Page, Banner, Menu, MenuItem, FAQCategory, FAQ
from modules.engagement.models import (
    RecentlyViewed, CompareList, CompareItem, ProductQuestion, ProductNotify
)
from modules.notifications.models import Notification, NotificationPreference, Subscriber
from modules.auth.models import RefreshToken
from modules.customizations.models import (
    CustomizationTemplate, CustomizationField, CustomizationOption,
    PrintArea, DesignLayer, UserCustomization, CustomizationAsset, OrderCustomization
)
from db.mixins import UidMixin


def generate_unique_uid() -> str:
    """Generate a 5-character alphanumeric unique ID."""
    chars = string.ascii_uppercase + string.digits
    return ''.join(random.choices(chars, k=5))


async def get_existing_uids(session: AsyncSession, model):
    """Get all existing uids for a model."""
    result = await session.execute(select(model.uid))
    return set([row[0] for row in result.all() if row[0] is not None])


async def add_uid_column_to_table(engine, table_name: str):
    """Add uid column to a table if it doesn't exist."""
    async with engine.connect() as conn:
        # Check if column exists
        result = await conn.execute(text(f"""
            SELECT COLUMN_NAME 
            FROM INFORMATION_SCHEMA.COLUMNS 
            WHERE TABLE_NAME = '{table_name}' AND COLUMN_NAME = 'uid'
        """))
        exists = result.fetchone()
        
        if not exists:
            # Add uid column
            await conn.execute(text(f"""
                ALTER TABLE {table_name} 
                ADD COLUMN uid VARCHAR(5)
            """))
            
            # Create index on uid
            await conn.execute(text(f"""
                CREATE INDEX idx_{table_name}_uid ON {table_name} (uid)
            """))
            
            # Add unique constraint
            await conn.execute(text(f"""
                ALTER TABLE {table_name} 
                ADD CONSTRAINT uq_{table_name}_uid UNIQUE (uid)
            """))
            
            await conn.commit()
            print(f"  ✓ Added uid column to {table_name}")
        else:
            print(f"  - uid column already exists in {table_name}")


async def populate_uid_for_model(session: AsyncSession, model, model_name: str):
    """Populate uid values for existing records in a model."""
    existing_uids = await get_existing_uids(session, model)
    
    # Get all records without uid
    result = await session.execute(
        select(model).where(model.uid.is_(None))
    )
    records = result.scalars().all()
    
    if not records:
        print(f"  - No records need uid population in {model_name}")
        return
    
    print(f"  → Populating {len(records)} records in {model_name}...")
    
    for record in records:
        # Generate unique uid
        while True:
            new_uid = generate_unique_uid()
            if new_uid not in existing_uids:
                existing_uids.add(new_uid)
                break
        
        record.uid = new_uid
    
    await session.commit()
    print(f"  ✓ Populated uid for {len(records)} records in {model_name}")


async def migrate_database():
    """Main migration function."""
    print("=" * 60)
    print("Starting UID Migration")
    print("=" * 60)
    
    engine = create_async_engine(settings.DATABASE_URL, echo=False)
    async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    
    try:
        # Step 1: Add uid columns to all tables
        print("\n1. Adding uid columns to tables...")
        
        # Get all table names from metadata
        tables_to_migrate = []
        for model in Base.registry.mappers:
            if hasattr(model.class_, 'uid'):
                tables_to_migrate.append((model.class_, model.class_.__tablename__))
        
        for model, table_name in tables_to_migrate:
            print(f"\nProcessing {table_name}...")
            await add_uid_column_to_table(engine, table_name)
        
        # Step 2: Populate uid for existing records
        print("\n2. Populating uid for existing records...")
        
        async with async_session() as session:
            for model, table_name in tables_to_migrate:
                await populate_uid_for_model(session, model, table_name)
        
        print("\n" + "=" * 60)
        print("✓ Migration completed successfully!")
        print("=" * 60)
        
    except Exception as e:
        print(f"\n✗ Migration failed: {e}")
        raise
    finally:
        await engine.dispose()


if __name__ == "__main__":
    asyncio.run(migrate_database())
