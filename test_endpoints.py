import asyncio
import os
import sys

TEST_DB = "test_ecommerce.db"

async def setup_test_env():
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    
    if os.path.exists(TEST_DB):
        os.remove(TEST_DB)
    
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
    
    test_db_url = f"sqlite+aiosqlite:///{TEST_DB}"
    
    engine = create_async_engine(
        test_db_url,
        echo=False,
        connect_args={"check_same_thread": False},
        poolclass=StaticPool
    )
    
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    await engine.dispose()
    
    print(f"Database {TEST_DB} created successfully!")
    
    import db.session as db_session
    
    test_engine = engine
    db_session.engine = test_engine
    db_session.AsyncSessionLocal = sessionmaker(
        bind=test_engine,
        class_=db_session.AsyncSession,
        expire_on_commit=False,
        autoflush=False,
    )
    
    return test_db_url

async def test_all_endpoints():
    await setup_test_env()
    
    from httpx import AsyncClient, ASGITransport
    from main import app
    
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url='http://test') as client:
        
        print("=" * 60)
        print("TESTING ALL E-COMMERCE BACKEND ENDPOINTS")
        print("=" * 60)
        
        token = None
        
        # ==================== HEALTH CHECKS ====================
        print("\n[1] Health Check")
        r = await client.get('/health')
        print(f"    GET /health - {r.status_code} - {r.json()}")
        
        # ==================== AUTH - REGISTER ====================
        print("\n[2] Register User")
        r = await client.post('/api/v1/auth/register', json={
            'email': 'admin@example.com',
            'password': 'Admin123',
            'first_name': 'Admin',
            'last_name': 'User'
        })
        print(f"    POST /api/v1/auth/register - {r.status_code}")
        if r.status_code == 201:
            user_data = r.json()
            print(f"    User created: {user_data.get('email')}")
        
        # ==================== AUTH - LOGIN ====================
        print("\n[3] Login User")
        r = await client.post('/api/v1/auth/login', json={
            'email': 'admin@example.com',
            'password': 'Admin123'
        })
        print(f"    POST /api/v1/auth/login - {r.status_code}")
        
        if r.status_code == 200:
            token_data = r.json()
            token = token_data.get('access_token')
            print(f"    Login successful, token: {token[:20]}...")
        
        headers = {"Authorization": f"Bearer {token}"} if token else {}
        
        # ==================== CATEGORIES ====================
        print("\n[4] Categories - CRUD")
        r = await client.post('/api/v1/categories/', json={
            'name': 'Electronics',
            'slug': 'electronics',
            'description': 'Electronic devices and accessories'
        }, headers=headers)
        print(f"    POST /api/v1/categories/ - {r.status_code}")
        
        r = await client.get('/api/v1/categories/')
        print(f"    GET /api/v1/categories/ - {r.status_code} - Count: {len(r.json()) if r.status_code == 200 else 0}")
        
        r = await client.get('/api/v1/categories/1')
        print(f"    GET /api/v1/categories/1 - {r.status_code}")
        
        r = await client.put('/api/v1/categories/1', json={'name': 'Electronics Updated'}, headers=headers)
        print(f"    PUT /api/v1/categories/1 - {r.status_code}")
        
        # ==================== PRODUCTS ====================
        print("\n[5] Products - CRUD")
        r = await client.post('/api/v1/products/', json={
            'category_id': 1,
            'name': 'iPhone 15 Pro',
            'slug': 'iphone-15-pro',
            'description': 'Latest iPhone model',
            'short_desc': 'Premium smartphone',
            'sku': 'IPHONE15PRO',
            'base_price': 999.99,
            'sale_price': 899.99,
            'brand': 'Apple',
            'tax_rate': 18.0
        }, headers=headers)
        print(f"    POST /api/v1/products/ - {r.status_code}")
        
        r = await client.get('/api/v1/products/')
        print(f"    GET /api/v1/products/ - {r.status_code}")
        
        r = await client.get('/api/v1/products/1')
        print(f"    GET /api/v1/products/1 - {r.status_code}")
        
        # ==================== CART ====================
        print("\n[6] Cart - CRUD")
        r = await client.get('/api/v1/cart/', headers=headers)
        print(f"    GET /api/v1/cart/ - {r.status_code}")
        
        r = await client.post('/api/v1/cart/items', json={
            'product_id': 1,
            'quantity': 2
        }, headers=headers)
        print(f"    POST /api/v1/cart/items - {r.status_code}")
        
        r = await client.get('/api/v1/cart/', headers=headers)
        print(f"    GET /api/v1/cart/ - {r.status_code}")
        
        r = await client.put('/api/v1/cart/items/1', json={'quantity': 5}, headers=headers)
        print(f"    PUT /api/v1/cart/items/1 - {r.status_code}")
        
        r = await client.delete('/api/v1/cart/items/1', headers=headers)
        print(f"    DELETE /api/v1/cart/items/1 - {r.status_code}")
        
        # ==================== WISHLIST ====================
        print("\n[7] Wishlist - CRUD")
        r = await client.get('/api/v1/wishlist/', headers=headers)
        print(f"    GET /api/v1/wishlist/ - {r.status_code}")
        
        r = await client.post('/api/v1/wishlist/1', headers=headers)
        print(f"    POST /api/v1/wishlist/1 - {r.status_code}")
        
        r = await client.delete('/api/v1/wishlist/1', headers=headers)
        print(f"    DELETE /api/v1/wishlist/1 - {r.status_code}")
        
        # ==================== ORDERS ====================
        print("\n[8] Orders - CRUD")
        r = await client.post('/api/v1/orders/', json={
            'items': [{'product_id': 1, 'quantity': 1}],
            'shipping_address': {'line1': '123 Main St', 'city': 'NYC', 'state': 'NY', 'zip': '10001', 'country': 'US'}
        }, headers=headers)
        print(f"    POST /api/v1/orders/ - {r.status_code}")
        
        r = await client.get('/api/v1/orders/', headers=headers)
        print(f"    GET /api/v1/orders/ - {r.status_code}")
        
        r = await client.get('/api/v1/orders/1', headers=headers)
        print(f"    GET /api/v1/orders/1 - {r.status_code}")
        
        # ==================== PAYMENTS ====================
        print("\n[9] Payments")
        r = await client.post('/api/v1/payments/initiate', json={
            'order_id': 1,
            'gateway': 'razorpay'
        }, headers=headers)
        print(f"    POST /api/v1/payments/initiate - {r.status_code}")
        
        # ==================== REVIEWS ====================
        print("\n[10] Reviews - CRUD")
        r = await client.get('/api/v1/reviews/product/1')
        print(f"    GET /api/v1/reviews/product/1 - {r.status_code}")
        
        r = await client.post('/api/v1/reviews/', json={
            'product_id': 1,
            'rating': 5,
            'title': 'Amazing product!',
            'body': 'Best purchase ever'
        }, headers=headers)
        print(f"    POST /api/v1/reviews/ - {r.status_code}")
        
        # ==================== COUPONS ====================
        print("\n[11] Coupons - CRUD")
        r = await client.get('/api/v1/coupons/')
        print(f"    GET /api/v1/coupons/ - {r.status_code}")
        
        r = await client.post('/api/v1/coupons/', json={
            'code': 'SAVE20',
            'discount_type': 'percentage',
            'discount_value': 20,
            'min_order_amount': 100,
            'max_uses': 100,
            'valid_from': '2024-01-01',
            'valid_until': '2024-12-31'
        }, headers=headers)
        print(f"    POST /api/v1/coupons/ - {r.status_code}")
        
        # ==================== INVENTORY ====================
        print("\n[12] Inventory")
        r = await client.get('/api/v1/inventory/product/1')
        print(f"    GET /api/v1/inventory/product/1 - {r.status_code}")
        
        # ==================== ADMIN ====================
        print("\n[13] Admin Dashboard")
        r = await client.get('/api/v1/admin/dashboard', headers=headers)
        print(f"    GET /api/v1/admin/dashboard - {r.status_code}")
        
        r = await client.get('/api/v1/admin/users', headers=headers)
        print(f"    GET /api/v1/admin/users - {r.status_code}")
        
        r = await client.get('/api/v1/admin/orders', headers=headers)
        print(f"    GET /api/v1/admin/orders - {r.status_code}")
        
        # ==================== USER PROFILE ====================
        print("\n[14] User Profile")
        r = await client.get('/api/v1/users/me', headers=headers)
        print(f"    GET /api/v1/users/me - {r.status_code}")
        
        r = await client.put('/api/v1/users/me', json={
            'first_name': 'Updated'
        }, headers=headers)
        print(f"    PUT /api/v1/users/me - {r.status_code}")
        
        print("\n" + "=" * 60)
        print("ALL ENDPOINT TESTS COMPLETED!")
        print("=" * 60)

if __name__ == "__main__":
    asyncio.run(test_all_endpoints())
