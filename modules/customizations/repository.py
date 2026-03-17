"""Data access layer for customization entities."""

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, delete
from sqlalchemy.orm import selectinload

from modules.customizations.models import (
    CustomizationTemplate,
    CustomizationField,
    CustomizationOption,
    PrintArea,
    DesignLayer,
    UserCustomization,
    CustomizationAsset,
    OrderCustomization,
)


class CustomizationRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    # ── Template ─────────────────────────────────────────────────────────

    async def get_template_by_product(self, product_id: int) -> CustomizationTemplate | None:
        stmt = (
            select(CustomizationTemplate)
            .where(CustomizationTemplate.product_id == product_id)
            .options(
                selectinload(CustomizationTemplate.fields).selectinload(
                    CustomizationField.options
                ),
                selectinload(CustomizationTemplate.print_areas).selectinload(
                    PrintArea.layers
                ),
            )
        )
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_template_by_id(self, template_id: int) -> CustomizationTemplate | None:
        stmt = (
            select(CustomizationTemplate)
            .where(CustomizationTemplate.id == template_id)
            .options(
                selectinload(CustomizationTemplate.fields).selectinload(
                    CustomizationField.options
                ),
                selectinload(CustomizationTemplate.print_areas).selectinload(
                    PrintArea.layers
                ),
            )
        )
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def create_template(self, product_id: int, **kwargs) -> CustomizationTemplate:
        template = CustomizationTemplate(product_id=product_id, **kwargs)
        self.db.add(template)
        await self.db.flush()
        await self.db.refresh(template)
        return template

    async def update_template(self, template_id: int, **kwargs) -> CustomizationTemplate | None:
        template = await self.get_template_by_id(template_id)
        if not template:
            return None
        for key, value in kwargs.items():
            if value is not None:
                setattr(template, key, value)
        await self.db.flush()
        await self.db.refresh(template)
        return template

    async def delete_template(self, template_id: int) -> bool:
        stmt = delete(CustomizationTemplate).where(CustomizationTemplate.id == template_id)
        result = await self.db.execute(stmt)
        return result.rowcount > 0

    # ── Field ────────────────────────────────────────────────────────────

    async def get_field_by_id(self, field_id: int) -> CustomizationField | None:
        stmt = (
            select(CustomizationField)
            .where(CustomizationField.id == field_id)
            .options(selectinload(CustomizationField.options))
        )
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def create_field(self, template_id: int, **kwargs) -> CustomizationField:
        field = CustomizationField(template_id=template_id, **kwargs)
        self.db.add(field)
        await self.db.flush()
        await self.db.refresh(field)
        return field

    async def update_field(self, field_id: int, **kwargs) -> CustomizationField | None:
        field = await self.get_field_by_id(field_id)
        if not field:
            return None
        for key, value in kwargs.items():
            if value is not None:
                setattr(field, key, value)
        await self.db.flush()
        await self.db.refresh(field)
        return field

    async def delete_field(self, field_id: int) -> bool:
        stmt = delete(CustomizationField).where(CustomizationField.id == field_id)
        result = await self.db.execute(stmt)
        return result.rowcount > 0

    # ── Option ───────────────────────────────────────────────────────────

    async def get_option_by_id(self, option_id: int) -> CustomizationOption | None:
        stmt = select(CustomizationOption).where(CustomizationOption.id == option_id)
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def create_option(self, field_id: int, **kwargs) -> CustomizationOption:
        option = CustomizationOption(field_id=field_id, **kwargs)
        self.db.add(option)
        await self.db.flush()
        await self.db.refresh(option)
        return option

    async def delete_option(self, option_id: int) -> bool:
        stmt = delete(CustomizationOption).where(CustomizationOption.id == option_id)
        result = await self.db.execute(stmt)
        return result.rowcount > 0

    # ── PrintArea ────────────────────────────────────────────────────────

    async def get_print_area_by_id(self, area_id: int) -> PrintArea | None:
        stmt = (
            select(PrintArea)
            .where(PrintArea.id == area_id)
            .options(selectinload(PrintArea.layers))
        )
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def create_print_area(self, template_id: int, **kwargs) -> PrintArea:
        area = PrintArea(template_id=template_id, **kwargs)
        self.db.add(area)
        await self.db.flush()
        await self.db.refresh(area)
        return area

    async def delete_print_area(self, area_id: int) -> bool:
        stmt = delete(PrintArea).where(PrintArea.id == area_id)
        result = await self.db.execute(stmt)
        return result.rowcount > 0

    # ── DesignLayer ──────────────────────────────────────────────────────

    async def get_layer_by_id(self, layer_id: int) -> DesignLayer | None:
        stmt = select(DesignLayer).where(DesignLayer.id == layer_id)
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def create_layer(self, print_area_id: int, **kwargs) -> DesignLayer:
        layer = DesignLayer(print_area_id=print_area_id, **kwargs)
        self.db.add(layer)
        await self.db.flush()
        await self.db.refresh(layer)
        return layer

    async def delete_layer(self, layer_id: int) -> bool:
        stmt = delete(DesignLayer).where(DesignLayer.id == layer_id)
        result = await self.db.execute(stmt)
        return result.rowcount > 0

    # ── UserCustomization ────────────────────────────────────────────────

    async def get_user_customization(self, customization_id: int) -> UserCustomization | None:
        stmt = (
            select(UserCustomization)
            .where(UserCustomization.id == customization_id)
            .options(selectinload(UserCustomization.assets))
        )
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_user_customizations(self, user_id: int) -> list[UserCustomization]:
        stmt = (
            select(UserCustomization)
            .where(UserCustomization.user_id == user_id)
            .options(selectinload(UserCustomization.assets))
            .order_by(UserCustomization.created_at.desc())
        )
        result = await self.db.execute(stmt)
        return list(result.scalars().all())

    async def create_user_customization(self, user_id: int, **kwargs) -> UserCustomization:
        uc = UserCustomization(user_id=user_id, **kwargs)
        self.db.add(uc)
        await self.db.flush()
        await self.db.refresh(uc)
        return uc

    async def update_user_customization(self, customization_id: int, **kwargs) -> UserCustomization | None:
        uc = await self.get_user_customization(customization_id)
        if not uc:
            return None
        for key, value in kwargs.items():
            if value is not None:
                setattr(uc, key, value)
        await self.db.flush()
        await self.db.refresh(uc)
        return uc

    # ── CustomizationAsset ───────────────────────────────────────────────

    async def get_asset_by_id(self, asset_id: int) -> CustomizationAsset | None:
        stmt = select(CustomizationAsset).where(CustomizationAsset.id == asset_id)
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def create_asset(self, **kwargs) -> CustomizationAsset:
        asset = CustomizationAsset(**kwargs)
        self.db.add(asset)
        await self.db.flush()
        await self.db.refresh(asset)
        return asset

    # ── OrderCustomization ───────────────────────────────────────────────

    async def get_order_customization(self, order_item_id: int) -> OrderCustomization | None:
        stmt = select(OrderCustomization).where(
            OrderCustomization.order_item_id == order_item_id
        )
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def create_order_customization(self, **kwargs) -> OrderCustomization:
        oc = OrderCustomization(**kwargs)
        self.db.add(oc)
        await self.db.flush()
        await self.db.refresh(oc)
        return oc
