from __future__ import annotations
from fastapi import APIRouter, Depends, Path
from sqlalchemy.ext.asyncio import AsyncSession
from db.session import get_db
from dependencies import get_current_admin
from core.responses import success_response, created_response, deleted_response
from modules.customizations.service import CustomizationService
from modules.customizations.schemas import (
    CustomizationTemplateCreate, CustomizationTemplateUpdate, CustomizationFieldCreate
)

admin_router = APIRouter(prefix="/admin/customizations", tags=["Admin – Customizations"],
                          dependencies=[Depends(get_current_admin)])
user_router  = APIRouter(prefix="/customizations", tags=["Customizations"])

@admin_router.post("/", status_code=201)
async def create_template(payload: CustomizationTemplateCreate, db: AsyncSession = Depends(get_db)):
    service = CustomizationService(db)
    t = await service.create_template(payload)
    return created_response(data=t.model_dump(mode="json"), message="Template created")

@admin_router.get("/product/{product_id}")
async def get_template(product_id: int = Path(..., gt=0), db: AsyncSession = Depends(get_db)):
    service = CustomizationService(db)
    t = await service.get_template_by_product(product_id)
    return success_response(data=t.model_dump(mode="json"))

@admin_router.put("/{template_id}")
async def update_template(template_id: int = Path(..., gt=0),
                           payload: CustomizationTemplateUpdate = ...,
                           db: AsyncSession = Depends(get_db)):
    service = CustomizationService(db)
    t = await service.update_template(template_id, payload)
    return success_response(data=t.model_dump(mode="json"), message="Template updated")

@admin_router.delete("/{template_id}")
async def delete_template(template_id: int = Path(..., gt=0), db: AsyncSession = Depends(get_db)):
    service = CustomizationService(db)
    await service.delete_template(template_id)
    return deleted_response(message="Template deleted")

@admin_router.post("/{template_id}/fields", status_code=201)
async def add_field(template_id: int = Path(..., gt=0),
                     payload: CustomizationFieldCreate = ...,
                     db: AsyncSession = Depends(get_db)):
    service = CustomizationService(db)
    field = await service.add_field(template_id, payload)
    return created_response(data=field.model_dump(mode="json"), message="Field added")

@admin_router.delete("/fields/{field_id}")
async def delete_field(field_id: int = Path(..., gt=0), db: AsyncSession = Depends(get_db)):
    service = CustomizationService(db)
    await service.delete_field(field_id)
    return deleted_response(message="Field deleted")

@user_router.get("/product/{product_id}")
async def public_get_template(product_id: int = Path(..., gt=0), db: AsyncSession = Depends(get_db)):
    service = CustomizationService(db)
    t = await service.get_template_by_product(product_id)
    return success_response(data=t.model_dump(mode="json"))

router = APIRouter()
router.include_router(admin_router)
router.include_router(user_router)
