from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from modules.cms.models import Page, Banner, Menu, MenuItem, FAQCategory, FAQ


class CMSRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_page_by_uid(self, uid: str) -> Page | None:
        result = await self.db.execute(select(Page).where(Page.uid == uid))
        return result.scalar_one_or_none()

    async def create_page(self, data: dict) -> Page:
        page = Page(**data)
        self.db.add(page)
        await self.db.flush()
        return page

    async def get_page_by_id(self, page_id: int) -> Page | None:
        result = await self.db.execute(select(Page).where(Page.id == page_id))
        return result.scalar_one_or_none()

    async def get_page_by_slug(self, slug: str) -> Page | None:
        result = await self.db.execute(select(Page).where(Page.slug == slug))
        return result.scalar_one_or_none()

    async def get_all_pages(self, published_only: bool = False) -> list[Page]:
        query = select(Page)
        if published_only:
            query = query.where(Page.is_published == True, Page.is_active == True)
        query = query.order_by(Page.sort_order, Page.title)
        result = await self.db.execute(query)
        return list(result.scalars().all())

    async def update_page(self, page_id: int, data: dict) -> Page | None:
        page = await self.get_page_by_id(page_id)
        if page:
            for key, value in data.items():
                setattr(page, key, value)
            await self.db.flush()
        return page

    async def delete_page(self, page_id: int) -> bool:
        page = await self.get_page_by_id(page_id)
        if page:
            await self.db.delete(page)
            await self.db.flush()
            return True
        return False

    async def create_banner(self, data: dict) -> Banner:
        banner = Banner(**data)
        self.db.add(banner)
        await self.db.flush()
        return banner

    async def get_banner_by_id(self, banner_id: int) -> Banner | None:
        result = await self.db.execute(select(Banner).where(Banner.id == banner_id))
        return result.scalar_one_or_none()

    async def get_banner_by_uid(self, uid: str) -> Banner | None:
        result = await self.db.execute(select(Banner).where(Banner.uid == uid))
        return result.scalar_one_or_none()

    async def get_active_banners(self, position: str = None) -> list[Banner]:
        query = select(Banner).where(Banner.is_active == True)
        if position:
            query = query.where(Banner.position == position)
        query = query.order_by(Banner.position_order)
        result = await self.db.execute(query)
        return list(result.scalars().all())

    async def update_banner(self, banner_id: int, data: dict) -> Banner | None:
        banner = await self.get_banner_by_id(banner_id)
        if banner:
            for key, value in data.items():
                setattr(banner, key, value)
            await self.db.flush()
        return banner

    async def delete_banner(self, banner_id: int) -> bool:
        banner = await self.get_banner_by_id(banner_id)
        if banner:
            await self.db.delete(banner)
            await self.db.flush()
            return True
        return False

    async def create_menu(self, data: dict) -> Menu:
        menu = Menu(**data)
        self.db.add(menu)
        await self.db.flush()
        return menu

    async def get_menu_by_id(self, menu_id: int) -> Menu | None:
        result = await self.db.execute(select(Menu).where(Menu.id == menu_id))
        return result.scalar_one_or_none()

    async def get_menu_by_uid(self, uid: str) -> Menu | None:
        result = await self.db.execute(select(Menu).where(Menu.uid == uid))
        return result.scalar_one_or_none()

    async def get_menu_by_location(self, location: str) -> Menu | None:
        result = await self.db.execute(select(Menu).where(Menu.location == location, Menu.is_active == True))
        return result.scalar_one_or_none()

    async def get_all_menus(self) -> list[Menu]:
        result = await self.db.execute(select(Menu).order_by(Menu.name))
        return list(result.scalars().all())

    async def update_menu(self, menu_id: int, data: dict) -> Menu | None:
        menu = await self.get_menu_by_id(menu_id)
        if menu:
            for key, value in data.items():
                setattr(menu, key, value)
            await self.db.flush()
        return menu

    async def delete_menu(self, menu_id: int) -> bool:
        menu = await self.get_menu_by_id(menu_id)
        if menu:
            await self.db.delete(menu)
            await self.db.flush()
            return True
        return False

    async def create_menu_item(self, data: dict) -> MenuItem:
        item = MenuItem(**data)
        self.db.add(item)
        await self.db.flush()
        return item

    async def delete_menu_item(self, item_id: int) -> bool:
        result = await self.db.execute(select(MenuItem).where(MenuItem.id == item_id))
        item = result.scalar_one_or_none()
        if item:
            await self.db.delete(item)
            await self.db.flush()
            return True
        return False

    async def get_menu_item_by_uid(self, uid: str) -> MenuItem | None:
        result = await self.db.execute(select(MenuItem).where(MenuItem.uid == uid))
        return result.scalar_one_or_none()

    async def create_faq_category(self, data: dict) -> FAQCategory:
        category = FAQCategory(**data)
        self.db.add(category)
        await self.db.flush()
        return category

    async def get_faq_category_by_id(self, category_id: int) -> FAQCategory | None:
        result = await self.db.execute(select(FAQCategory).where(FAQCategory.id == category_id))
        return result.scalar_one_or_none()

    async def get_faq_category_by_uid(self, uid: str) -> FAQCategory | None:
        result = await self.db.execute(select(FAQCategory).where(FAQCategory.uid == uid))
        return result.scalar_one_or_none()

    async def get_all_faq_categories(self) -> list[FAQCategory]:
        result = await self.db.execute(select(FAQCategory).where(FAQCategory.is_active == True).order_by(FAQCategory.sort_order))
        return list(result.scalars().all())

    async def delete_faq_category(self, category_id: int) -> bool:
        category = await self.get_faq_category_by_id(category_id)
        if category:
            await self.db.delete(category)
            await self.db.flush()
            return True
        return False

    async def create_faq(self, data: dict) -> FAQ:
        faq = FAQ(**data)
        self.db.add(faq)
        await self.db.flush()
        return faq

    async def get_faq_by_id(self, faq_id: int) -> FAQ | None:
        result = await self.db.execute(select(FAQ).where(FAQ.id == faq_id))
        return result.scalar_one_or_none()

    async def get_faq_by_uid(self, uid: str) -> FAQ | None:
        result = await self.db.execute(select(FAQ).where(FAQ.uid == uid))
        return result.scalar_one_or_none()

    async def get_faqs_by_category(self, category_id: int) -> list[FAQ]:
        result = await self.db.execute(select(FAQ).where(FAQ.category_id == category_id, FAQ.is_active == True).order_by(FAQ.sort_order))
        return list(result.scalars().all())

    async def get_all_faqs(self) -> list[FAQ]:
        result = await self.db.execute(select(FAQ).where(FAQ.is_active == True).order_by(FAQ.sort_order))
        return list(result.scalars().all())

    async def update_faq(self, faq_id: int, data: dict) -> FAQ | None:
        faq = await self.get_faq_by_id(faq_id)
        if faq:
            for key, value in data.items():
                setattr(faq, key, value)
            await self.db.flush()
        return faq

    async def delete_faq(self, faq_id: int) -> bool:
        faq = await self.get_faq_by_id(faq_id)
        if faq:
            await self.db.delete(faq)
            await self.db.flush()
            return True
        return False
