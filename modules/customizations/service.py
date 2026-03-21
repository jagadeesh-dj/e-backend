from __future__ import annotations
from sqlalchemy.ext.asyncio import AsyncSession
from core.exceptions import NotFoundException, ConflictException
from modules.customizations.repository import CustomizationRepository
from modules.customizations.schemas import (
    CustomizationTemplateCreate, CustomizationTemplateUpdate,
    CustomizationTemplateOut, CustomizationFieldCreate, CustomizationFieldOut
)

class CustomizationService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.repo = CustomizationRepository(db)

    async def create_template(self, payload: CustomizationTemplateCreate) -> CustomizationTemplateOut:
        existing = await self.repo.get_by_product_id(payload.product_id)
        if existing:
            raise ConflictException("Customization template already exists for this product")
        data = payload.model_dump(exclude={"fields"})
        fields = [f.model_dump() for f in payload.fields]
        template = await self.repo.create(data, fields)
        return CustomizationTemplateOut.model_validate(template)

    async def get_template_by_product(self, product_id: int) -> CustomizationTemplateOut:
        template = await self.repo.get_by_product_id(product_id)
        if not template:
            raise NotFoundException("Customization template not found")
        return CustomizationTemplateOut.model_validate(template)

    async def update_template(self, template_id: int,
                               payload: CustomizationTemplateUpdate) -> CustomizationTemplateOut:
        template = await self.repo.get_by_id(template_id)
        if not template:
            raise NotFoundException("Template not found")
        updated = await self.repo.update(template_id, payload.model_dump(exclude_unset=True))
        return CustomizationTemplateOut.model_validate(updated)

    async def delete_template(self, template_id: int) -> None:
        template = await self.repo.get_by_id(template_id)
        if not template:
            raise NotFoundException("Template not found")
        await self.repo.delete(template_id)

    async def add_field(self, template_id: int,
                         payload: CustomizationFieldCreate) -> CustomizationFieldOut:
        template = await self.repo.get_by_id(template_id)
        if not template:
            raise NotFoundException("Template not found")
        field = await self.repo.add_field(template_id, payload.model_dump())
        return CustomizationFieldOut.model_validate(field)

    async def delete_field(self, field_id: int) -> None:
        deleted = await self.repo.delete_field(field_id)
        if not deleted:
            raise NotFoundException("Field not found")
