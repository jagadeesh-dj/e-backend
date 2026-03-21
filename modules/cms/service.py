from sqlalchemy.ext.asyncio import AsyncSession
from modules.cms.repository import CMSRepository
from modules.cms import schemas
from core.exceptions import NotFoundException


class CMSService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.repository = CMSRepository(db)

    async def create_page(self, data: schemas.PageCreate) -> schemas.PageOut:
        result = await self.repository.create_page(data.model_dump())
        await self.db.commit()
        return schemas.PageOut.model_validate(result)

    async def get_page(self, page_id: int) -> schemas.PageOut:
        page = await self.repository.get_page_by_id(page_id)
        if not page:
            raise NotFoundException("Page not found")
        return schemas.PageOut.model_validate(page)

    async def get_page_by_uid(self, uid: str) -> schemas.PageOut:
        """Get page by uid"""
        page = await self.repository.get_page_by_uid(uid)
        if not page:
            raise NotFoundException("Page not found")
        return schemas.PageOut.model_validate(page)

    async def get_page_by_slug(self, slug: str) -> schemas.PageOut:
        page = await self.repository.get_page_by_slug(slug)
        if not page:
            raise NotFoundException("Page not found")
        return schemas.PageOut.model_validate(page)

    async def get_all_pages(self, published_only: bool = False) -> list[schemas.PageOut]:
        pages = await self.repository.get_all_pages(published_only)
        return [schemas.PageOut.model_validate(p) for p in pages]

    async def update_page(self, page_id: int, data: schemas.PageUpdate) -> schemas.PageOut:
        page = await self.repository.update_page(page_id, data.model_dump(exclude_unset=True))
        if not page:
            raise NotFoundException("Page not found")
        await self.db.commit()
        return schemas.PageOut.model_validate(page)

    async def update_page_by_uid(self, uid: str, data: schemas.PageUpdate) -> schemas.PageOut:
        """Update page by uid"""
        page = await self.repository.get_page_by_uid(uid)
        if not page:
            raise NotFoundException("Page not found")
        updated = await self.repository.update_page(page.id, data.model_dump(exclude_unset=True))
        if not updated:
            raise NotFoundException("Page not found")
        await self.db.commit()
        return schemas.PageOut.model_validate(updated)

    async def delete_page(self, page_id: int) -> bool:
        result = await self.repository.delete_page(page_id)
        if not result:
            raise NotFoundException("Page not found")
        await self.db.commit()
        return True

    async def delete_page_by_uid(self, uid: str) -> bool:
        """Delete page by uid"""
        page = await self.repository.get_page_by_uid(uid)
        if not page:
            raise NotFoundException("Page not found")
        result = await self.repository.delete_page(page.id)
        if not result:
            raise NotFoundException("Page not found")
        await self.db.commit()
        return True

    async def create_banner(self, data: schemas.BannerCreate) -> schemas.BannerOut:
        result = await self.repository.create_banner(data.model_dump())
        await self.db.commit()
        return schemas.BannerOut.model_validate(result)

    async def get_banner(self, banner_id: int) -> schemas.BannerOut:
        banner = await self.repository.get_banner_by_id(banner_id)
        if not banner:
            raise NotFoundException("Banner not found")
        return schemas.BannerOut.model_validate(banner)

    async def get_banner_by_uid(self, uid: str) -> schemas.BannerOut:
        """Get banner by uid"""
        banner = await self.repository.get_banner_by_uid(uid)
        if not banner:
            raise NotFoundException("Banner not found")
        return schemas.BannerOut.model_validate(banner)

    async def get_active_banners(self, position: str = None) -> list[schemas.BannerOut]:
        banners = await self.repository.get_active_banners(position)
        return [schemas.BannerOut.model_validate(b) for b in banners]

    async def update_banner(self, banner_id: int, data: schemas.BannerUpdate) -> schemas.BannerOut:
        banner = await self.repository.update_banner(banner_id, data.model_dump(exclude_unset=True))
        if not banner:
            raise NotFoundException("Banner not found")
        await self.db.commit()
        return schemas.BannerOut.model_validate(banner)

    async def update_banner_by_uid(self, uid: str, data: schemas.BannerUpdate) -> schemas.BannerOut:
        """Update banner by uid"""
        banner = await self.repository.get_banner_by_uid(uid)
        if not banner:
            raise NotFoundException("Banner not found")
        updated = await self.repository.update_banner(banner.id, data.model_dump(exclude_unset=True))
        if not updated:
            raise NotFoundException("Banner not found")
        await self.db.commit()
        return schemas.BannerOut.model_validate(updated)

    async def delete_banner(self, banner_id: int) -> bool:
        result = await self.repository.delete_banner(banner_id)
        if not result:
            raise NotFoundException("Banner not found")
        await self.db.commit()
        return True

    async def delete_banner_by_uid(self, uid: str) -> bool:
        """Delete banner by uid"""
        banner = await self.repository.get_banner_by_uid(uid)
        if not banner:
            raise NotFoundException("Banner not found")
        result = await self.repository.delete_banner(banner.id)
        if not result:
            raise NotFoundException("Banner not found")
        await self.db.commit()
        return True

    async def create_menu(self, data: schemas.MenuCreate) -> schemas.MenuOut:
        result = await self.repository.create_menu(data.model_dump())
        await self.db.commit()
        return schemas.MenuOut.model_validate(result)

    async def get_menu(self, menu_id: int) -> schemas.MenuOut:
        menu = await self.repository.get_menu_by_id(menu_id)
        if not menu:
            raise NotFoundException("Menu not found")
        return schemas.MenuOut.model_validate(menu)

    async def get_menu_by_uid(self, uid: str) -> schemas.MenuOut:
        """Get menu by uid"""
        menu = await self.repository.get_menu_by_uid(uid)
        if not menu:
            raise NotFoundException("Menu not found")
        return schemas.MenuOut.model_validate(menu)

    async def get_menu_by_location(self, location: str) -> schemas.MenuOut:
        menu = await self.repository.get_menu_by_location(location)
        if not menu:
            raise NotFoundException("Menu not found")
        return schemas.MenuOut.model_validate(menu)

    async def get_all_menus(self) -> list[schemas.MenuOut]:
        menus = await self.repository.get_all_menus()
        return [schemas.MenuOut.model_validate(m) for m in menus]

    async def add_menu_item(self, menu_id: int, data: schemas.MenuItemCreate) -> schemas.MenuItemOut:
        data_dict = data.model_dump()
        data_dict["menu_id"] = menu_id
        result = await self.repository.create_menu_item(data_dict)
        await self.db.commit()
        return schemas.MenuItemOut.model_validate(result)

    async def delete_menu_item(self, item_id: int) -> bool:
        result = await self.repository.delete_menu_item(item_id)
        await self.db.commit()
        return result

    async def delete_menu_item_by_uid(self, uid: str) -> bool:
        """Delete menu item by uid"""
        item = await self.repository.get_menu_item_by_uid(uid)
        if not item:
            raise NotFoundException("Menu item not found")
        result = await self.repository.delete_menu_item(item.id)
        await self.db.commit()
        return result

    async def create_faq_category(self, data: schemas.FAQCategoryCreate) -> schemas.FAQCategoryOut:
        result = await self.repository.create_faq_category(data.model_dump())
        await self.db.commit()
        return schemas.FAQCategoryOut.model_validate(result)

    async def get_all_faq_categories(self) -> list[schemas.FAQCategoryOut]:
        categories = await self.repository.get_all_faq_categories()
        return [schemas.FAQCategoryOut.model_validate(c) for c in categories]

    async def create_faq(self, data: schemas.FAQCreate) -> schemas.FAQOut:
        result = await self.repository.create_faq(data.model_dump())
        await self.db.commit()
        return schemas.FAQOut.model_validate(result)

    async def get_faqs_by_category(self, category_id: int) -> list[schemas.FAQOut]:
        faqs = await self.repository.get_faqs_by_category(category_id)
        return [schemas.FAQOut.model_validate(f) for f in faqs]

    async def get_all_faqs(self) -> list[schemas.FAQOut]:
        faqs = await self.repository.get_all_faqs()
        return [schemas.FAQOut.model_validate(f) for f in faqs]

    async def update_faq(self, faq_id: int, data: schemas.FAQUpdate) -> schemas.FAQOut:
        faq = await self.repository.update_faq(faq_id, data.model_dump(exclude_unset=True))
        if not faq:
            raise NotFoundException("FAQ not found")
        await self.db.commit()
        return schemas.FAQOut.model_validate(faq)

    async def update_faq_by_uid(self, uid: str, data: schemas.FAQUpdate) -> schemas.FAQOut:
        """Update FAQ by uid"""
        faq = await self.repository.get_faq_by_uid(uid)
        if not faq:
            raise NotFoundException("FAQ not found")
        updated = await self.repository.update_faq(faq.id, data.model_dump(exclude_unset=True))
        if not updated:
            raise NotFoundException("FAQ not found")
        await self.db.commit()
        return schemas.FAQOut.model_validate(updated)

    async def delete_faq(self, faq_id: int) -> bool:
        result = await self.repository.delete_faq(faq_id)
        if not result:
            raise NotFoundException("FAQ not found")
        await self.db.commit()
        return True

    async def delete_faq_by_uid(self, uid: str) -> bool:
        """Delete FAQ by uid"""
        faq = await self.repository.get_faq_by_uid(uid)
        if not faq:
            raise NotFoundException("FAQ not found")
        result = await self.repository.delete_faq(faq.id)
        if not result:
            raise NotFoundException("FAQ not found")
        await self.db.commit()
        return True
