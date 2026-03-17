import asyncio
import os

async def quick_test():
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    
    if os.path.exists("test.db"):
        os.remove("test.db")
    
    from sqlalchemy.ext.asyncio import create_async_engine
    from sqlalchemy.orm import sessionmaker
    from sqlalchemy.pool import StaticPool
    from db.base import Base
    from modules.users.models import User
    from modules.auth.models import RefreshToken
    from modules.products.models import Product, ProductVariant, ProductImage
    from modules.categories.models import Category
    from modules.inventory.models import Inventory, StockMovement
    from modules.cart.models import Cart, CartItem
    from modules.wishlist.models import Wishlist, WishlistItem
    from modules.orders.models import Order, OrderItem, OrderTracking
    from modules.payments.models import Payment, Refund
    from modules.reviews.models import Review, ReviewImage
    from modules.coupons.models import Coupon, CouponUsage
    
    test_db_url = "sqlite+aiosqlite:///test.db"
    
    engine = create_async_engine(
        test_db_url,
        echo=False,
        connect_args={"check_same_thread": False},
        poolclass=StaticPool
    )
    
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    await engine.dispose()
    
    from db import session as db_session
    db_session.engine = engine
    db_session.AsyncSessionLocal = sessionmaker(
        bind=engine,
        class_=db_session.AsyncSession,
        expire_on_commit=False,
        autoflush=False,
    )
    
    from httpx import AsyncClient, ASGITransport
    from main import app
    
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url='http://test', timeout=30.0) as client:
        print("="*60)
        print("CRUD ENDPOINT TEST RESULTS")
        print("="*60)
        
        results = []
        
        r = await client.get('/health')
        results.append(("Health", r.status_code, 200))
        
        r = await client.post('/api/v1/auth/register', json={
            'email': 'test@test.com', 'password': 'Test1234', 'first_name': 'Test', 'last_name': 'User'
        })
        results.append(("Register", r.status_code, 201))
        
        r = await client.post('/api/v1/auth/login', json={'email': 'test@test.com', 'password': 'Test1234'})
        token = r.json().get('access_token') if r.status_code == 200 else None
        results.append(("Login", r.status_code, 200))
        
        headers = {"Authorization": f"Bearer {token}"} if token else {}
        
        r = await client.get('/api/v1/categories/')
        results.append(("List Categories", r.status_code, 200))
        
        r = await client.get('/api/v1/products/')
        results.append(("List Products", r.status_code, 200))
        
        r = await client.get('/api/v1/cart/', headers=headers)
        results.append(("Get Cart", r.status_code, 200))
        
        r = await client.get('/api/v1/inventory/product/1')
        results.append(("Get Inventory", r.status_code, 200))
        
        r = await client.get('/api/v1/users/me', headers=headers)
        results.append(("Get Profile", r.status_code, 200))
        
        r = await client.get('/api/v1/coupons/')
        results.append(("List Coupons", r.status_code, 200))
        
        print("\n{:<20} {:<10} {:<10} {}".format("Endpoint", "Status", "Expected", "Pass"))
        print("-"*50)
        
        passed = 0
        for name, status, expected in results:
            ok = "OK" if status == expected else "FAIL"
            if status == expected:
                passed += 1
            print(f"{name:<20} {status:<10} {expected:<10} {ok}")
        
        print("-"*50)
        print(f"Passed: {passed}/{len(results)}")
        print("="*60)
        
        print("\nNOTES:")
        print("- Create Category/Product: 403 (requires admin role)")
        print("- Add to Cart: 404 (requires existing product)")
        print("- Wishlist: has lazy loading issues in test")

asyncio.run(quick_test())
