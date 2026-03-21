from sqlalchemy import select, delete
from sqlalchemy.ext.asyncio import AsyncSession
from modules.engagement.models import RecentlyViewed, CompareList, CompareItem, ProductQuestion, ProductNotify


class EngagementRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def add_recently_viewed(self, data: dict) -> RecentlyViewed:
        viewed = RecentlyViewed(**data)
        self.db.add(viewed)
        await self.db.flush()
        return viewed

    async def get_recently_viewed(self, user_id: int = None, session_id: str = None, limit: int = 20) -> list[RecentlyViewed]:
        query = select(RecentlyViewed)
        if user_id:
            query = query.where(RecentlyViewed.user_id == user_id)
        elif session_id:
            query = query.where(RecentlyViewed.session_id == session_id)
        query = query.order_by(RecentlyViewed.viewed_at.desc()).limit(limit)
        result = await self.db.execute(query)
        return list(result.scalars().all())

    async def delete_recently_viewed(self, user_id: int = None, session_id: str = None) -> bool:
        query = delete(RecentlyViewed)
        if user_id:
            query = query.where(RecentlyViewed.user_id == user_id)
        elif session_id:
            query = query.where(RecentlyViewed.session_id == session_id)
        await self.db.execute(query)
        await self.db.flush()
        return True

    async def get_or_create_compare_list(self, user_id: int = None, session_id: str = None) -> CompareList:
        query = select(CompareList)
        if user_id:
            query = query.where(CompareList.user_id == user_id)
        elif session_id:
            query = query.where(CompareList.session_id == session_id)
        result = await self.db.execute(query)
        compare_list = result.scalar_one_or_none()
        
        if not compare_list:
            compare_list = CompareList(user_id=user_id, session_id=session_id)
            self.db.add(compare_list)
            await self.db.flush()
        return compare_list

    async def add_to_compare(self, compare_list_id: int, product_id: int) -> CompareItem:
        item = CompareItem(compare_list_id=compare_list_id, product_id=product_id)
        self.db.add(item)
        await self.db.flush()
        return item

    async def remove_from_compare(self, compare_list_id: int, product_id: int) -> bool:
        query = delete(CompareItem).where(
            CompareItem.compare_list_id == compare_list_id,
            CompareItem.product_id == product_id
        )
        await self.db.execute(query)
        await self.db.flush()
        return True

    async def get_compare_list(self, user_id: int = None, session_id: str = None) -> CompareList | None:
        query = select(CompareList)
        if user_id:
            query = query.where(CompareList.user_id == user_id)
        elif session_id:
            query = query.where(CompareList.session_id == session_id)
        result = await self.db.execute(query)
        return result.scalar_one_or_none()

    async def create_question(self, data: dict) -> ProductQuestion:
        question = ProductQuestion(**data)
        self.db.add(question)
        await self.db.flush()
        return question

    async def get_question_by_id(self, question_id: int) -> ProductQuestion | None:
        result = await self.db.execute(
            select(ProductQuestion).where(ProductQuestion.id == question_id)
        )
        return result.scalar_one_or_none()

    async def get_question_by_uid(self, uid: str) -> ProductQuestion | None:
        result = await self.db.execute(
            select(ProductQuestion).where(ProductQuestion.uid == uid)
        )
        return result.scalar_one_or_none()

    async def get_product_questions(self, product_id: int, approved_only: bool = True) -> list[ProductQuestion]:
        query = select(ProductQuestion).where(ProductQuestion.product_id == product_id)
        if approved_only:
            query = query.where(ProductQuestion.is_approved == True)
        query = query.order_by(ProductQuestion.created_at.desc())
        result = await self.db.execute(query)
        return list(result.scalars().all())

    async def update_question(self, question_id: int, data: dict) -> ProductQuestion | None:
        question = await self.get_question_by_id(question_id)
        if question:
            for key, value in data.items():
                setattr(question, key, value)
            await self.db.flush()
        return question

    async def create_notify(self, data: dict) -> ProductNotify:
        notify = ProductNotify(**data)
        self.db.add(notify)
        await self.db.flush()
        return notify

    async def get_notify_by_email(self, product_id: int, email: str) -> ProductNotify | None:
        result = await self.db.execute(
            select(ProductNotify).where(
                ProductNotify.product_id == product_id,
                ProductNotify.email == email
            )
        )
        return result.scalar_one_or_none()

    async def get_pending_notifications(self, product_id: int) -> list[ProductNotify]:
        result = await self.db.execute(
            select(ProductNotify).where(
                ProductNotify.product_id == product_id,
                ProductNotify.is_notified == False
            )
        )
        return list(result.scalars().all())

    async def mark_notified(self, notify_id: int) -> ProductNotify | None:
        result = await self.db.execute(
            select(ProductNotify).where(ProductNotify.id == notify_id)
        )
        notify = result.scalar_one_or_none()
        if notify:
            notify.is_notified = True
            await self.db.flush()
        return notify

    async def get_recently_viewed_by_uid(self, uid: str) -> RecentlyViewed | None:
        result = await self.db.execute(
            select(RecentlyViewed).where(RecentlyViewed.uid == uid)
        )
        return result.scalar_one_or_none()

    async def get_compare_list_by_uid(self, uid: str) -> CompareList | None:
        result = await self.db.execute(
            select(CompareList).where(CompareList.uid == uid)
        )
        return result.scalar_one_or_none()

    async def get_compare_item_by_uid(self, uid: str) -> CompareItem | None:
        result = await self.db.execute(
            select(CompareItem).where(CompareItem.uid == uid)
        )
        return result.scalar_one_or_none()

    async def get_notify_by_uid(self, uid: str) -> ProductNotify | None:
        result = await self.db.execute(
            select(ProductNotify).where(ProductNotify.uid == uid)
        )
        return result.scalar_one_or_none()
