from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from dependencies import get_db, get_current_user
from modules.cms import schemas, service as cms_service
from core.responses import success_response

router = APIRouter(prefix="/cms", tags=["CMS"])


@router.post("/pages", response_model=success_response)
async def create_page(
    data: schemas.PageCreate,
    db: AsyncSession = Depends(get_db)
):
    svc = cms_service.CMSService(db)
    result = await svc.create_page(data)
    return success_response(data=result)


@router.get("/pages", response_model=success_response)
async def get_all_pages(
    published_only: bool = False,
    db: AsyncSession = Depends(get_db)
):
    svc = cms_service.CMSService(db)
    result = await svc.get_all_pages(published_only)
    return success_response(data=result)


@router.get("/pages/{slug}", response_model=success_response)
async def get_page_by_slug(
    slug: str,
    db: AsyncSession = Depends(get_db)
):
    svc = cms_service.CMSService(db)
    result = await svc.get_page_by_slug(slug)
    return success_response(data=result)


@router.get("/pages/uid/{uid}", response_model=success_response)
async def get_page_by_uid(
    uid: str,
    db: AsyncSession = Depends(get_db)
):
    svc = cms_service.CMSService(db)
    result = await svc.get_page_by_uid(uid)
    return success_response(data=result)


@router.put("/pages/{page_id}", response_model=success_response)
async def update_page(
    page_id: int,
    data: schemas.PageUpdate,
    db: AsyncSession = Depends(get_db)
):
    svc = cms_service.CMSService(db)
    result = await svc.update_page(page_id, data)
    return success_response(data=result)


@router.delete("/pages/{page_id}", response_model=success_response)
async def delete_page(
    page_id: int,
    db: AsyncSession = Depends(get_db)
):
    svc = cms_service.CMSService(db)
    await svc.delete_page(page_id)
    return success_response(message="Page deleted")


@router.post("/banners", response_model=success_response)
async def create_banner(
    data: schemas.BannerCreate,
    db: AsyncSession = Depends(get_db)
):
    svc = cms_service.CMSService(db)
    result = await svc.create_banner(data)
    return success_response(data=result)


@router.get("/banners", response_model=success_response)
async def get_banners(
    position: str = None,
    db: AsyncSession = Depends(get_db)
):
    svc = cms_service.CMSService(db)
    result = await svc.get_active_banners(position)
    return success_response(data=result)


@router.put("/banners/{banner_id}", response_model=success_response)
async def update_banner(
    banner_id: int,
    data: schemas.BannerUpdate,
    db: AsyncSession = Depends(get_db)
):
    svc = cms_service.CMSService(db)
    result = await svc.update_banner(banner_id, data)
    return success_response(data=result)


@router.get("/banners/uid/{uid}", response_model=success_response)
async def get_banner_by_uid(
    uid: str,
    db: AsyncSession = Depends(get_db)
):
    svc = cms_service.CMSService(db)
    result = await svc.get_banner_by_uid(uid)
    return success_response(data=result)


@router.delete("/banners/{banner_id}", response_model=success_response)
async def delete_banner(
    banner_id: int,
    db: AsyncSession = Depends(get_db)
):
    svc = cms_service.CMSService(db)
    await svc.delete_banner(banner_id)
    return success_response(message="Banner deleted")


@router.post("/menus", response_model=success_response)
async def create_menu(
    data: schemas.MenuCreate,
    db: AsyncSession = Depends(get_db)
):
    svc = cms_service.CMSService(db)
    result = await svc.create_menu(data)
    return success_response(data=result)


@router.get("/menus", response_model=success_response)
async def get_all_menus(
    db: AsyncSession = Depends(get_db)
):
    svc = cms_service.CMSService(db)
    result = await svc.get_all_menus()
    return success_response(data=result)


@router.get("/menus/location/{location}", response_model=success_response)
async def get_menu_by_location(
    location: str,
    db: AsyncSession = Depends(get_db)
):
    svc = cms_service.CMSService(db)
    result = await svc.get_menu_by_location(location)
    return success_response(data=result)


@router.get("/menus/uid/{uid}", response_model=success_response)
async def get_menu_by_uid(
    uid: str,
    db: AsyncSession = Depends(get_db)
):
    svc = cms_service.CMSService(db)
    result = await svc.get_menu_by_uid(uid)
    return success_response(data=result)


@router.post("/menus/{menu_id}/items", response_model=success_response)
async def add_menu_item(
    menu_id: int,
    data: schemas.MenuItemCreate,
    db: AsyncSession = Depends(get_db)
):
    svc = cms_service.CMSService(db)
    result = await svc.add_menu_item(menu_id, data)
    return success_response(data=result)


@router.delete("/menu-items/{item_id}", response_model=success_response)
async def delete_menu_item(
    item_id: int,
    db: AsyncSession = Depends(get_db)
):
    svc = cms_service.CMSService(db)
    await svc.delete_menu_item(item_id)
    return success_response(message="Menu item deleted")


@router.get("/menu-items/uid/{uid}", response_model=success_response)
async def get_menu_item_by_uid(
    uid: str,
    db: AsyncSession = Depends(get_db)
):
    svc = cms_service.CMSService(db)
    result = await svc.get_menu_item_by_uid(uid)
    return success_response(data=result)


@router.post("/faqs/categories", response_model=success_response)
async def create_faq_category(
    data: schemas.FAQCategoryCreate,
    db: AsyncSession = Depends(get_db)
):
    svc = cms_service.CMSService(db)
    result = await svc.create_faq_category(data)
    return success_response(data=result)


@router.get("/faqs/categories", response_model=success_response)
async def get_faq_categories(
    db: AsyncSession = Depends(get_db)
):
    svc = cms_service.CMSService(db)
    result = await svc.get_all_faq_categories()
    return success_response(data=result)


@router.get("/faqs/categories/uid/{uid}", response_model=success_response)
async def get_faq_category_by_uid(
    uid: str,
    db: AsyncSession = Depends(get_db)
):
    svc = cms_service.CMSService(db)
    result = await svc.get_faq_category_by_uid(uid)
    return success_response(data=result)


@router.post("/faqs", response_model=success_response)
async def create_faq(
    data: schemas.FAQCreate,
    db: AsyncSession = Depends(get_db)
):
    svc = cms_service.CMSService(db)
    result = await svc.create_faq(data)
    return success_response(data=result)


@router.get("/faqs", response_model=success_response)
async def get_faqs(
    category_id: int = None,
    db: AsyncSession = Depends(get_db)
):
    svc = cms_service.CMSService(db)
    if category_id:
        result = await svc.get_faqs_by_category(category_id)
    else:
        result = await svc.get_all_faqs()
    return success_response(data=result)


@router.put("/faqs/{faq_id}", response_model=success_response)
async def update_faq(
    faq_id: int,
    data: schemas.FAQUpdate,
    db: AsyncSession = Depends(get_db)
):
    svc = cms_service.CMSService(db)
    result = await svc.update_faq(faq_id, data)
    return success_response(data=result)


@router.delete("/faqs/{faq_id}", response_model=success_response)
async def delete_faq(
    faq_id: int,
    db: AsyncSession = Depends(get_db)
):
    svc = cms_service.CMSService(db)
    await svc.delete_faq(faq_id)
    return success_response(message="FAQ deleted")


@router.get("/faqs/uid/{uid}", response_model=success_response)
async def get_faq_by_uid(
    uid: str,
    db: AsyncSession = Depends(get_db)
):
    svc = cms_service.CMSService(db)
    result = await svc.get_faq_by_uid(uid)
    return success_response(data=result)
