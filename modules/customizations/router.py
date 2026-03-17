"""API routes for customizable products — admin + user endpoints."""

from fastapi import APIRouter, Depends, File, Query, UploadFile
from sqlalchemy.ext.asyncio import AsyncSession

from db.session import get_db
from dependencies import get_current_admin, get_current_user
from core.responses import (
    success_response,
    created_response,
    deleted_response,
)
from modules.customizations.service import CustomizationService
from modules.customizations.schemas import (
    CustomizationTemplateCreate,
    CustomizationTemplateUpdate,
    CustomizationFieldCreate,
    CustomizationFieldUpdate,
    CustomizationOptionCreate,
    PrintAreaCreate,
    DesignLayerCreate,
    UserCustomizationCreate,
    AddCustomizedProductToCart,
)

# ═════════════════════════════════════════════════════════════════════════════
#  ADMIN ROUTES
# ═════════════════════════════════════════════════════════════════════════════

admin_router = APIRouter(
    prefix="/admin/customizations",
    tags=["Admin – Customizations"],
    dependencies=[Depends(get_current_admin)],
)


# ── Template CRUD ────────────────────────────────────────────────────────────

@admin_router.post("/products/{product_id}/template", status_code=201)
async def create_template(
    product_id: int,
    payload: CustomizationTemplateCreate,
    db: AsyncSession = Depends(get_db),
):
    svc = CustomizationService(db)
    template = await svc.create_template(product_id, payload)
    return created_response(
        data=template.model_dump(mode="json"),
        message="Customization template created",
    )


@admin_router.get("/templates/{template_id}")
async def get_template(
    template_id: int,
    db: AsyncSession = Depends(get_db),
):
    svc = CustomizationService(db)
    template = await svc.get_template(template_id)
    return success_response(
        data=template.model_dump(mode="json"),
        message="Template retrieved",
    )


@admin_router.put("/templates/{template_id}")
async def update_template(
    template_id: int,
    payload: CustomizationTemplateUpdate,
    db: AsyncSession = Depends(get_db),
):
    svc = CustomizationService(db)
    template = await svc.update_template(template_id, payload)
    return success_response(
        data=template.model_dump(mode="json"),
        message="Template updated",
    )


@admin_router.delete("/templates/{template_id}", status_code=204)
async def delete_template(
    template_id: int,
    db: AsyncSession = Depends(get_db),
):
    svc = CustomizationService(db)
    await svc.delete_template(template_id)
    return deleted_response(message="Template deleted")


# ── Field CRUD ───────────────────────────────────────────────────────────────

@admin_router.post("/templates/{template_id}/fields", status_code=201)
async def add_field(
    template_id: int,
    payload: CustomizationFieldCreate,
    db: AsyncSession = Depends(get_db),
):
    svc = CustomizationService(db)
    field = await svc.add_field(template_id, payload)
    return created_response(
        data=field.model_dump(mode="json"),
        message="Field added",
    )


@admin_router.put("/fields/{field_id}")
async def update_field(
    field_id: int,
    payload: CustomizationFieldUpdate,
    db: AsyncSession = Depends(get_db),
):
    svc = CustomizationService(db)
    field = await svc.update_field(field_id, payload)
    return success_response(
        data=field.model_dump(mode="json"),
        message="Field updated",
    )


@admin_router.delete("/fields/{field_id}", status_code=204)
async def delete_field(
    field_id: int,
    db: AsyncSession = Depends(get_db),
):
    svc = CustomizationService(db)
    await svc.delete_field(field_id)
    return deleted_response(message="Field deleted")


# ── Option CRUD ──────────────────────────────────────────────────────────────

@admin_router.post("/fields/{field_id}/options", status_code=201)
async def add_option(
    field_id: int,
    payload: CustomizationOptionCreate,
    db: AsyncSession = Depends(get_db),
):
    svc = CustomizationService(db)
    option = await svc.add_option(field_id, payload)
    return created_response(
        data=option.model_dump(mode="json"),
        message="Option added",
    )


@admin_router.delete("/options/{option_id}", status_code=204)
async def delete_option(
    option_id: int,
    db: AsyncSession = Depends(get_db),
):
    svc = CustomizationService(db)
    await svc.delete_option(option_id)
    return deleted_response(message="Option deleted")


# ── PrintArea CRUD ───────────────────────────────────────────────────────────

@admin_router.post("/templates/{template_id}/print-areas", status_code=201)
async def add_print_area(
    template_id: int,
    payload: PrintAreaCreate,
    db: AsyncSession = Depends(get_db),
):
    svc = CustomizationService(db)
    area = await svc.add_print_area(template_id, payload)
    return created_response(
        data=area.model_dump(mode="json"),
        message="Print area added",
    )


@admin_router.delete("/print-areas/{area_id}", status_code=204)
async def delete_print_area(
    area_id: int,
    db: AsyncSession = Depends(get_db),
):
    svc = CustomizationService(db)
    await svc.delete_print_area(area_id)
    return deleted_response(message="Print area deleted")


# ── DesignLayer CRUD ─────────────────────────────────────────────────────────

@admin_router.post("/print-areas/{area_id}/layers", status_code=201)
async def add_layer(
    area_id: int,
    payload: DesignLayerCreate,
    db: AsyncSession = Depends(get_db),
):
    svc = CustomizationService(db)
    layer = await svc.add_layer(area_id, payload)
    return created_response(
        data=layer.model_dump(mode="json"),
        message="Design layer added",
    )


@admin_router.delete("/layers/{layer_id}", status_code=204)
async def delete_layer(
    layer_id: int,
    db: AsyncSession = Depends(get_db),
):
    svc = CustomizationService(db)
    await svc.delete_layer(layer_id)
    return deleted_response(message="Design layer deleted")


# ═════════════════════════════════════════════════════════════════════════════
#  USER ROUTES
# ═════════════════════════════════════════════════════════════════════════════

user_router = APIRouter(
    prefix="/customizations",
    tags=["Customizations"],
)


@user_router.get("/products/{product_id}/template")
async def get_product_template(
    product_id: int,
    db: AsyncSession = Depends(get_db),
):
    """Load the customization template for a product page (public)."""
    svc = CustomizationService(db)
    template = await svc.get_template_by_product(product_id)
    return success_response(
        data=template.model_dump(mode="json"),
        message="Template retrieved",
    )


@user_router.post("/", status_code=201)
async def save_customization(
    payload: UserCustomizationCreate,
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Save a user's customization for a product."""
    svc = CustomizationService(db)
    uc = await svc.save_user_customization(current_user.id, payload)
    return created_response(
        data=uc.model_dump(mode="json"),
        message="Customization saved",
    )


@user_router.get("/{customization_id}")
async def get_customization(
    customization_id: int,
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    svc = CustomizationService(db)
    uc = await svc.get_user_customization(customization_id, current_user.id)
    return success_response(
        data=uc.model_dump(mode="json"),
        message="Customization retrieved",
    )


@user_router.post("/upload-asset", status_code=201)
async def upload_asset(
    file: UploadFile = File(...),
    customization_id: int | None = Query(None),
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Upload an image for use in a customization."""
    svc = CustomizationService(db)
    asset = await svc.upload_asset(current_user.id, file, customization_id)
    return created_response(
        data=asset.model_dump(mode="json"),
        message="Asset uploaded",
    )


@user_router.post("/cart/add-customized-product", status_code=201)
async def add_customized_product_to_cart(
    payload: AddCustomizedProductToCart,
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Add a customized product to the cart using a saved customization."""
    from modules.customizations.repository import CustomizationRepository
    from modules.cart.service import CartService

    repo = CustomizationRepository(db)
    uc = await repo.get_user_customization(payload.customization_id)
    if not uc:
        from core.exceptions import NotFoundException
        raise NotFoundException("Customization not found")
    if uc.user_id != current_user.id:
        from core.exceptions import BadRequestException
        raise BadRequestException("Customization does not belong to user")

    # Build the customization data dict for the cart (matches existing cart schema).
    customization_data = {
        "customization_id": uc.id,
        "template_id": uc.template_id,
        "field_values": uc.field_values,
        "preview_url": uc.preview_url,
        "source": "customizer",
    }

    cart_svc = CartService(db)
    result = await cart_svc.add_item(
        user_id=current_user.id,
        session_id=None,
        product_id=uc.product_id,
        quantity=payload.quantity,
        variant_id=uc.variant_id,
        customization=customization_data,
    )
    return created_response(data=result, message="Customized product added to cart")
