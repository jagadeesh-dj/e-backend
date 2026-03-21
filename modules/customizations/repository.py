from __future__ import annotations
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, delete
from sqlalchemy.orm import selectinload
from typing import Optional
from modules.customizations.models import CustomizationTemplate, CustomizationField

class CustomizationRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_by_product_id(self, product_id: int) -> CustomizationTemplate | None:
        stmt = (
            select(CustomizationTemplate)
            .options(selectinload(CustomizationTemplate.fields))
            .where(CustomizationTemplate.product_id == product_id)
        )
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_by_id(self, template_id: int) -> CustomizationTemplate | None:
        stmt = (
            select(CustomizationTemplate)
            .options(selectinload(CustomizationTemplate.fields))
            .where(CustomizationTemplate.id == template_id)
        )
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def create(self, data: dict, fields: list[dict]) -> CustomizationTemplate:
        template = CustomizationTemplate(**data)
        self.db.add(template)
        await self.db.flush()
        for field_data in fields:
            field_data["template_id"] = template.id
            self.db.add(CustomizationField(**field_data))
        await self.db.flush()
        await self.db.refresh(template)
        return template

    async def update(self, template_id: int, data: dict) -> CustomizationTemplate | None:
        template = await self.get_by_id(template_id)
        if not template:
            return None
        for k, v in data.items():
            if v is not None:
                setattr(template, k, v)
        await self.db.flush()
        await self.db.refresh(template)
        return template

    async def delete(self, template_id: int) -> bool:
        stmt = delete(CustomizationTemplate).where(CustomizationTemplate.id == template_id)
        result = await self.db.execute(stmt)
        return result.rowcount > 0

    async def add_field(self, template_id: int, field_data: dict) -> CustomizationField:
        field_data["template_id"] = template_id
        field = CustomizationField(**field_data)
        self.db.add(field)
        await self.db.flush()
        await self.db.refresh(field)
        return field

    async def delete_field(self, field_id: int) -> bool:
        stmt = delete(CustomizationField).where(CustomizationField.id == field_id)
        result = await self.db.execute(stmt)
        return result.rowcount > 0
