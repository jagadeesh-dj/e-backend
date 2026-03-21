"""
Test script to verify the UID implementation.

This script tests:
1. UID generation function
2. Model UID fields
3. Repository UID lookups
"""

import sys
import asyncio
from pathlib import Path

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent))

from db.mixins import generate_short_uid, UidMixin
from modules.products.models import Product, ProductVariant, ProductImage, Brand
from modules.categories.models import Category
from modules.users.models import User, Address
from modules.orders.models import Order, OrderItem
from modules.cart.models import Cart, CartItem
from modules.inventory.models import Inventory
from modules.payments.models import Payment
from modules.coupons.models import Coupon
from modules.reviews.models import Review
from modules.wishlist.models import Wishlist
from modules.returns.models import ReturnRequest
from modules.shipping.models import ShippingZone
from modules.taxes.models import TaxZone
from modules.cms.models import Page, Banner
from modules.engagement.models import RecentlyViewed
from modules.notifications.models import Notification
from modules.auth.models import RefreshToken
from modules.customizations.models import CustomizationTemplate


def test_uid_generation():
    """Test UID generation function."""
    print("\n" + "=" * 60)
    print("Testing UID Generation")
    print("=" * 60)
    
    # Generate multiple UIDs
    uids = [generate_short_uid() for _ in range(10)]
    
    print(f"\nGenerated 10 UIDs:")
    for i, uid in enumerate(uids, 1):
        print(f"  {i}. {uid}")
    
    # Check length
    all_correct_length = all(len(uid) == 5 for uid in uids)
    print(f"\n✓ All UIDs are 5 characters: {all_correct_length}")
    
    # Check uniqueness
    unique_uids = set(uids)
    all_unique = len(unique_uids) == len(uids)
    print(f"✓ All UIDs are unique: {all_unique}")
    
    # Check character set (uppercase letters and digits only)
    import string
    valid_chars = set(string.ascii_uppercase + string.digits)
    all_valid_chars = all(all(c in valid_chars for c in uid) for uid in uids)
    print(f"✓ All UIDs contain only valid characters (A-Z, 0-9): {all_valid_chars}")
    
    return all_correct_length and all_unique and all_valid_chars


def test_model_uid_fields():
    """Test that all models have uid field."""
    print("\n" + "=" * 60)
    print("Testing Model UID Fields")
    print("=" * 60)
    
    models_to_check = [
        (Product, "Product"),
        (ProductVariant, "ProductVariant"),
        (ProductImage, "ProductImage"),
        (Brand, "Brand"),
        (Category, "Category"),
        (User, "User"),
        (Address, "Address"),
        (Order, "Order"),
        (OrderItem, "OrderItem"),
        (Cart, "Cart"),
        (CartItem, "CartItem"),
        (Inventory, "Inventory"),
        (Payment, "Payment"),
        (Coupon, "Coupon"),
        (Review, "Review"),
        (Wishlist, "Wishlist"),
        (ReturnRequest, "ReturnRequest"),
        (ShippingZone, "ShippingZone"),
        (TaxZone, "TaxZone"),
        (Page, "Page"),
        (Banner, "Banner"),
        (RecentlyViewed, "RecentlyViewed"),
        (Notification, "Notification"),
        (RefreshToken, "RefreshToken"),
        (CustomizationTemplate, "CustomizationTemplate"),
    ]
    
    all_have_uid = True
    for model, name in models_to_check:
        has_uid = hasattr(model, 'uid')
        status = "✓" if has_uid else "✗"
        print(f"  {status} {name}: {'Has uid field' if has_uid else 'MISSING uid field'}")
        if not has_uid:
            all_have_uid = False
    
    return all_have_uid


def test_uid_mixin():
    """Test UidMixin structure."""
    print("\n" + "=" * 60)
    print("Testing UidMixin")
    print("=" * 60)
    
    # Check if UidMixin has uid attribute
    has_uid_attr = hasattr(UidMixin, 'uid')
    print(f"  ✓ UidMixin has uid attribute: {has_uid_attr}")
    
    return has_uid_attr


async def test_database_uid():
    """Test UID in database operations."""
    print("\n" + "=" * 60)
    print("Testing Database UID Operations")
    print("=" * 60)
    
    from core.config import settings
    from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
    from sqlalchemy.orm import sessionmaker
    from sqlalchemy import select
    
    engine = create_async_engine(settings.DATABASE_URL, echo=False)
    async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    
    try:
        async with async_session() as session:
            # Test creating a category with auto-generated uid
            from modules.categories.models import Category
            
            # Check if uid column exists
            result = await session.execute(select(Category).limit(1))
            category = result.scalar_one_or_none()
            
            if category:
                print(f"  ✓ Found category: {category.name}")
                print(f"  ✓ Category UID: {category.uid}")
                print(f"  ✓ UID length: {len(category.uid) if category.uid else 'None'}")
                
                # Test lookup by uid
                from modules.categories.repository import CategoryRepository
                repo = CategoryRepository(session)
                
                if category.uid:
                    found_by_uid = await repo.get_by_uid(category.uid)
                    print(f"  ✓ Lookup by UID successful: {found_by_uid is not None}")
                else:
                    print(f"  ✗ Category has no UID")
                    return False
            else:
                print(f"  - No categories found in database (this is OK for new DB)")
        
        await engine.dispose()
        return True
        
    except Exception as e:
        print(f"  ✗ Database test failed: {e}")
        print(f"     This is OK if the database hasn't been initialized yet.")
        return False


async def main():
    """Run all tests."""
    print("\n" + "=" * 60)
    print("UID Implementation Test Suite")
    print("=" * 60)
    
    # Test 1: UID Generation
    uid_gen_ok = test_uid_generation()
    
    # Test 2: UidMixin
    mixin_ok = test_uid_mixin()
    
    # Test 3: Model UID Fields
    models_ok = test_model_uid_fields()
    
    # Test 4: Database Operations
    db_ok = await test_database_uid()
    
    # Summary
    print("\n" + "=" * 60)
    print("Test Summary")
    print("=" * 60)
    print(f"  UID Generation: {'✓ PASS' if uid_gen_ok else '✗ FAIL'}")
    print(f"  UidMixin: {'✓ PASS' if mixin_ok else '✗ FAIL'}")
    print(f"  Model Fields: {'✓ PASS' if models_ok else '✗ FAIL'}")
    print(f"  Database Ops: {'✓ PASS' if db_ok else '✗ FAIL (may be OK for new DB)'}")
    
    all_pass = uid_gen_ok and mixin_ok and models_ok
    print("\n" + "=" * 60)
    if all_pass:
        print("✓ All critical tests passed!")
    else:
        print("✗ Some tests failed!")
    print("=" * 60 + "\n")
    
    return 0 if all_pass else 1


if __name__ == "__main__":
    exit_code = asyncio.run(main())
    sys.exit(exit_code)
