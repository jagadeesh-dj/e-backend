"""Business logic for the customizations module."""

import uuid
from pathlib import Path

from fastapi import UploadFile
from sqlalchemy.ext.asyncio import AsyncSession

from core.config import settings
from core.exceptions import BadRequestException, NotFoundException
from modules.customizations.repository import CustomizationRepository
from modules.customizations.schemas import (
    CustomizationTemplateCreate,
    CustomizationTemplateUpdate,
    CustomizationTemplateOut,
    CustomizationFieldCreate,
    CustomizationFieldUpdate,
    CustomizationFieldOut,
    CustomizationOptionCreate,
    CustomizationOptionOut,
    PrintAreaCreate,
    PrintAreaOut,
    DesignLayerCreate,
    DesignLayerOut,
    UserCustomizationCreate,
    UserCustomizationOut,
    CustomizationAssetOut,
    OrderCustomizationOut,
)
from modules.products.repository import ProductRepository


class CustomizationService:
    def __init__(self, db: AsyncSession):
        self.repo = CustomizationRepository(db)
        self.product_repo = ProductRepository(db)

    # ── Template management ──────────────────────────────────────────────

    async def create_template(
        self, product_id: int, payload: CustomizationTemplateCreate
    ) -> CustomizationTemplateOut:
        product = await self.product_repo.get_by_id(product_id)
        if not product:
            raise NotFoundException("Product not found")

        existing = await self.repo.get_template_by_product(product_id)
        if existing:
            raise BadRequestException(
                "This product already has a customization template"
            )

        template = await self.repo.create_template(
            product_id=product_id, **payload.model_dump()
        )
        # Reload with relationships
        template = await self.repo.get_template_by_id(template.id)
        return CustomizationTemplateOut.model_validate(template)

    async def get_template_by_product(
        self, product_id: int
    ) -> CustomizationTemplateOut:
        template = await self.repo.get_template_by_product(product_id)
        if not template:
            raise NotFoundException("Customization template not found for this product")
        return CustomizationTemplateOut.model_validate(template)

    async def get_template(self, template_id: int) -> CustomizationTemplateOut:
        template = await self.repo.get_template_by_id(template_id)
        if not template:
            raise NotFoundException("Customization template not found")
        return CustomizationTemplateOut.model_validate(template)

    async def update_template(
        self, template_id: int, payload: CustomizationTemplateUpdate
    ) -> CustomizationTemplateOut:
        data = payload.model_dump(exclude_unset=True)
        template = await self.repo.update_template(template_id, **data)
        if not template:
            raise NotFoundException("Customization template not found")
        template = await self.repo.get_template_by_id(template_id)
        return CustomizationTemplateOut.model_validate(template)

    async def delete_template(self, template_id: int) -> None:
        deleted = await self.repo.delete_template(template_id)
        if not deleted:
            raise NotFoundException("Customization template not found")

    # ── Field management ─────────────────────────────────────────────────

    async def add_field(
        self, template_id: int, payload: CustomizationFieldCreate
    ) -> CustomizationFieldOut:
        template = await self.repo.get_template_by_id(template_id)
        if not template:
            raise NotFoundException("Customization template not found")

        field = await self.repo.create_field(
            template_id=template_id, **payload.model_dump()
        )
        field = await self.repo.get_field_by_id(field.id)
        return CustomizationFieldOut.model_validate(field)

    async def update_field(
        self, field_id: int, payload: CustomizationFieldUpdate
    ) -> CustomizationFieldOut:
        data = payload.model_dump(exclude_unset=True)
        field = await self.repo.update_field(field_id, **data)
        if not field:
            raise NotFoundException("Customization field not found")
        field = await self.repo.get_field_by_id(field_id)
        return CustomizationFieldOut.model_validate(field)

    async def delete_field(self, field_id: int) -> None:
        deleted = await self.repo.delete_field(field_id)
        if not deleted:
            raise NotFoundException("Customization field not found")

    # ── Option management ────────────────────────────────────────────────

    async def add_option(
        self, field_id: int, payload: CustomizationOptionCreate
    ) -> CustomizationOptionOut:
        field = await self.repo.get_field_by_id(field_id)
        if not field:
            raise NotFoundException("Customization field not found")

        option = await self.repo.create_option(
            field_id=field_id, **payload.model_dump()
        )
        return CustomizationOptionOut.model_validate(option)

    async def delete_option(self, option_id: int) -> None:
        deleted = await self.repo.delete_option(option_id)
        if not deleted:
            raise NotFoundException("Customization option not found")

    # ── PrintArea management ─────────────────────────────────────────────

    async def add_print_area(
        self, template_id: int, payload: PrintAreaCreate
    ) -> PrintAreaOut:
        template = await self.repo.get_template_by_id(template_id)
        if not template:
            raise NotFoundException("Customization template not found")

        area = await self.repo.create_print_area(
            template_id=template_id, **payload.model_dump()
        )
        area = await self.repo.get_print_area_by_id(area.id)
        return PrintAreaOut.model_validate(area)

    async def delete_print_area(self, area_id: int) -> None:
        deleted = await self.repo.delete_print_area(area_id)
        if not deleted:
            raise NotFoundException("Print area not found")

    # ── DesignLayer management ───────────────────────────────────────────

    async def add_layer(
        self, print_area_id: int, payload: DesignLayerCreate
    ) -> DesignLayerOut:
        area = await self.repo.get_print_area_by_id(print_area_id)
        if not area:
            raise NotFoundException("Print area not found")

        layer = await self.repo.create_layer(
            print_area_id=print_area_id, **payload.model_dump()
        )
        return DesignLayerOut.model_validate(layer)

    async def delete_layer(self, layer_id: int) -> None:
        deleted = await self.repo.delete_layer(layer_id)
        if not deleted:
            raise NotFoundException("Design layer not found")

    # ── Asset upload ─────────────────────────────────────────────────────

    async def upload_asset(
        self, user_id: int, file: UploadFile, customization_id: int | None = None
    ) -> CustomizationAssetOut:
        # Validate MIME type
        allowed = getattr(
            settings,
            "ALLOWED_CUSTOM_ASSET_TYPES",
            ["image/jpeg", "image/png", "image/webp", "image/svg+xml"],
        )
        if file.content_type not in allowed:
            raise BadRequestException(
                f"File type '{file.content_type}' is not allowed. "
                f"Accepted: {', '.join(allowed)}"
            )

        max_size = getattr(settings, "MAX_CUSTOM_ASSET_SIZE", 10 * 1024 * 1024)
        contents = await file.read()
        if len(contents) > max_size:
            max_mb = max_size // (1024 * 1024)
            raise BadRequestException(f"File too large. Maximum size is {max_mb}MB")

        # Store file
        subdir = getattr(settings, "CUSTOMIZATION_UPLOAD_DIR", "custom_designs")
        upload_dir = Path(settings.UPLOAD_DIR) / subdir / "assets"
        upload_dir.mkdir(parents=True, exist_ok=True)

        ext = Path(file.filename or "upload.png").suffix or ".png"
        filename = f"{uuid.uuid4()}{ext}"
        file_path = upload_dir / filename
        with open(file_path, "wb") as f:
            f.write(contents)

        stored_url = f"/uploads/{subdir}/assets/{filename}"

        asset = await self.repo.create_asset(
            user_id=user_id,
            user_customization_id=customization_id,
            original_filename=file.filename or "upload",
            stored_path=stored_url,
            file_size=len(contents),
            mime_type=file.content_type or "application/octet-stream",
        )
        return CustomizationAssetOut.model_validate(asset)

    # ── User Customization ───────────────────────────────────────────────

    async def save_user_customization(
        self, user_id: int, payload: UserCustomizationCreate
    ) -> UserCustomizationOut:
        template = await self.repo.get_template_by_id(payload.template_id)
        if not template:
            raise NotFoundException("Customization template not found")
        if not template.is_active:
            raise BadRequestException("Customization template is inactive")

        # Validate required fields
        for field in template.fields:
            field_val = payload.field_values.get(str(field.id))
            if field.is_required and not field_val:
                raise BadRequestException(
                    f"Field '{field.name}' is required"
                )

        uc = await self.repo.create_user_customization(
            user_id=user_id,
            template_id=payload.template_id,
            product_id=payload.product_id,
            variant_id=payload.variant_id,
            field_values=payload.field_values,
            preview_url=payload.preview_url,
            is_complete=payload.is_complete,
        )
        uc = await self.repo.get_user_customization(uc.id)
        return UserCustomizationOut.model_validate(uc)

    async def get_user_customization(
        self, customization_id: int, user_id: int
    ) -> UserCustomizationOut:
        uc = await self.repo.get_user_customization(customization_id)
        if not uc:
            raise NotFoundException("User customization not found")
        if uc.user_id != user_id:
            raise BadRequestException("Customization does not belong to user")
        return UserCustomizationOut.model_validate(uc)

    # ── Order customization snapshot ────────────────────────────────────

    async def create_order_customization_snapshot(
        self, order_item_id: int, user_customization_id: int
    ) -> OrderCustomizationOut:
        """Freeze user customization data into an order-bound snapshot."""
        uc = await self.repo.get_user_customization(user_customization_id)
        if not uc:
            raise NotFoundException("User customization not found")

        template = await self.repo.get_template_by_id(uc.template_id)
        template_out = CustomizationTemplateOut.model_validate(template)

        asset_urls = [a.stored_path for a in uc.assets] if uc.assets else None

        oc = await self.repo.create_order_customization(
            order_item_id=order_item_id,
            user_customization_id=user_customization_id,
            template_snapshot=template_out.model_dump(mode="json"),
            field_values=uc.field_values,
            asset_urls=asset_urls,
            preview_url=uc.preview_url,
            production_status="pending",
        )
        return OrderCustomizationOut.model_validate(oc)
