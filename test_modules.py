"""Quick test script to verify products and customizations modules."""

from modules.products.repository import ProductRepository
from modules.products.schemas import (
    ProductCreate,
    ProductUpdate,
    ProductOut,
    ProductImageCreate,
    ProductVariantCreate,
    ProductType,
)
from modules.customizations.repository import CustomizationRepository
from modules.customizations.schemas import (
    CustomizationTemplateCreate,
    CustomizationTemplateUpdate,
    CustomizationFieldCreate,
    CustomizationFieldUpdate,
    CustomizationFieldType,
    CustomizationPrintAreaCreate,
    PrintArea,
    CustomizationStatus,
)


def test_schemas():
    """Test schema validation."""
    print("Testing Products schemas...")
    
    # Test ProductCreate schema
    try:
        product_schema = ProductCreate(
            category_id=1,
            name="Test Product",
            description="A test product description",
            short_desc="Test product",
            base_price=99.99,
            sale_price=79.99,
            currency="INR",
            tax_rate=18.0,
            is_active=True,
            is_featured=False,
            product_type=ProductType.SIMPLE,
        )
        print("  ✓ ProductCreate schema validation passed")
    except Exception as e:
        print(f"  ✗ ProductCreate schema validation failed: {e}")
        return False
    
    # Test ProductUpdate schema
    try:
        update_schema = ProductUpdate(
            name="Updated Product",
            base_price=109.99,
            is_active=True,
        )
        print("  ✓ ProductUpdate schema validation passed")
    except Exception as e:
        print(f"  ✗ ProductUpdate schema validation failed: {e}")
        return False
    
    # Test ProductImageCreate schema
    try:
        image_schema = ProductImageCreate(
            url="https://example.com/image.jpg",
            alt_text="Product image",
            is_primary=True,
            sort_order=0,
        )
        print("  ✓ ProductImageCreate schema validation passed")
    except Exception as e:
        print(f"  ✗ ProductImageCreate schema validation failed: {e}")
        return False
    
    # Test ProductVariantCreate schema
    try:
        variant_schema = ProductVariantCreate(
            sku="TEST-001",
            name="Test Variant",
            attributes={"size": "M", "color": "Red"},
            price=99.99,
            sale_price=79.99,
            is_active=True,
        )
        print("  ✓ ProductVariantCreate schema validation passed")
    except Exception as e:
        print(f"  ✗ ProductVariantCreate schema validation failed: {e}")
        return False
    
    print("\nTesting Customizations schemas...")
    
    # Test CustomizationFieldCreate schema
    try:
        field_schema = CustomizationFieldCreate(
            field_type=CustomizationFieldType.TEXT,
            label="Enter Name",
            placeholder="Your name",
            helper_text="Max 50 characters",
            is_required=True,
            max_length=50,
            extra_charge=0.0,
        )
        print("  ✓ CustomizationFieldCreate schema validation passed")
    except Exception as e:
        print(f"  ✗ CustomizationFieldCreate schema validation failed: {e}")
        return False
    
    # Test CustomizationFieldCreate with dropdown (requires options)
    try:
        dropdown_field = CustomizationFieldCreate(
            field_type=CustomizationFieldType.DROPDOWN,
            label="Select Color",
            is_required=True,
            options=[
                {"label": "Red", "value": "red"},
                {"label": "Blue", "value": "blue"},
            ],
            extra_charge=0.0,
        )
        print("  ✓ CustomizationFieldCreate (dropdown) schema validation passed")
    except Exception as e:
        print(f"  ✗ CustomizationFieldCreate (dropdown) schema validation failed: {e}")
        return False
    
    # Test CustomizationPrintAreaCreate schema
    try:
        area_schema = CustomizationPrintAreaCreate(
            area=PrintArea.FRONT,
            label="Front Print",
            width_mm=100,
            height_mm=100,
            canvas_x=0,
            canvas_y=0,
            canvas_width=100,
            canvas_height=100,
        )
        print("  ✓ CustomizationPrintAreaCreate schema validation passed")
    except Exception as e:
        print(f"  ✗ CustomizationPrintAreaCreate schema validation failed: {e}")
        return False
    
    # Test CustomizationTemplateCreate schema
    try:
        template_schema = CustomizationTemplateCreate(
            name="Photo Mug Customization",
            description="Customize your photo mug",
            preview_enabled=True,
            is_active=True,
            fields=[
                CustomizationFieldCreate(
                    field_type=CustomizationFieldType.TEXT,
                    label="Enter Name",
                    is_required=True,
                    max_length=50,
                    extra_charge=0.0,
                )
            ],
            print_areas=[
                CustomizationPrintAreaCreate(
                    area=PrintArea.FRONT,
                    label="Front Print",
                    width_mm=100,
                    height_mm=100,
                )
            ],
        )
        print("  ✓ CustomizationTemplateCreate schema validation passed")
    except Exception as e:
        print(f"  ✗ CustomizationTemplateCreate schema validation failed: {e}")
        return False
    
    # Test CustomizationTemplateUpdate schema
    try:
        update_schema = CustomizationTemplateUpdate(
            name="Updated Template",
            is_active=False,
        )
        print("  ✓ CustomizationTemplateUpdate schema validation passed")
    except Exception as e:
        print(f"  ✗ CustomizationTemplateUpdate schema validation failed: {e}")
        return False
    
    # Test CustomizationStatus enum
    try:
        status = CustomizationStatus.SUBMITTED
        assert status.value == "submitted"
        print("  ✓ CustomizationStatus enum validation passed")
    except Exception as e:
        print(f"  ✗ CustomizationStatus enum validation failed: {e}")
        return False
    
    return True


def test_repositories():
    """Test repository imports."""
    print("\nTesting repository imports...")
    
    try:
        # Test ProductRepository
        print("  ✓ ProductRepository import successful")
        
        # Test CustomizationRepository
        print("  ✓ CustomizationRepository import successful")
        
        return True
    except Exception as e:
        print(f"  ✗ Repository import failed: {e}")
        return False


def test_services():
    """Test service imports."""
    print("\nTesting service imports...")
    
    try:
        from modules.products.service import ProductService
        print("  ✓ ProductService import successful")
        
        from modules.customizations.service import CustomizationService
        print("  ✓ CustomizationService import successful")
        
        return True
    except Exception as e:
        print(f"  ✗ Service import failed: {e}")
        return False


def test_routers():
    """Test router imports."""
    print("\nTesting router imports...")
    
    try:
        from modules.products.router import (
            router as products_router,
            admin_router as products_admin_router,
            user_router as products_user_router,
            public_router as products_public_router,
        )
        print("  ✓ Products routers import successful")
        
        from modules.customizations.router import (
            router as customizations_router,
            admin_router as customizations_admin_router,
            user_router as customizations_user_router,
            public_router as customizations_public_router,
        )
        print("  ✓ Customizations routers import successful")
        
        return True
    except Exception as e:
        print(f"  ✗ Router import failed: {e}")
        return False


def test_main_app():
    """Test main app import."""
    print("\nTesting main app import...")
    
    try:
        from main import app
        print(f"  ✓ App title: {app.title}")
        
        # Count routes
        products_routes = [r for r in app.router.routes if hasattr(r, 'path') and 'products' in r.path]
        custom_routes = [r for r in app.router.routes if hasattr(r, 'path') and 'customization' in r.path]
        
        print(f"  ✓ Products routes: {len(products_routes)}")
        print(f"  ✓ Customizations routes: {len(custom_routes)}")
        
        return True
    except Exception as e:
        print(f"  ✗ Main app import failed: {e}")
        return False


if __name__ == "__main__":
    print("=" * 60)
    print("PRODUCTION-GRADE MODULES VERIFICATION")
    print("=" * 60)
    
    all_passed = True
    
    all_passed &= test_repositories()
    all_passed &= test_services()
    all_passed &= test_routers()
    all_passed &= test_schemas()
    all_passed &= test_main_app()
    
    print("\n" + "=" * 60)
    if all_passed:
        print("✅ ALL TESTS PASSED!")
    else:
        print("❌ SOME TESTS FAILED!")
    print("=" * 60)
