from sqlalchemy.ext.asyncio import AsyncSession
from modules.engagement.repository import EngagementRepository
from modules.engagement import schemas
from core.exceptions import NotFoundException
from datetime import datetime


class EngagementService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.repository = EngagementRepository(db)

    async def add_recently_viewed(self, user_id: int = None, session_id: str = None, product_id: int = None) -> schemas.RecentlyViewedOut:
        if not product_id:
            raise NotFoundException("Product ID is required")

        data = {
            "user_id": user_id,
            "session_id": session_id,
            "product_id": product_id,
            "viewed_at": datetime.utcnow().isoformat()
        }
        result = await self.repository.add_recently_viewed(data)
        return schemas.RecentlyViewedOut.model_validate(result)

    async def get_recently_viewed_by_uid(self, uid: str) -> schemas.RecentlyViewedOut:
        """Get recently viewed item by uid"""
        result = await self.repository.get_recently_viewed_by_uid(uid)
        if not result:
            raise NotFoundException("Recently viewed item not found")
        return schemas.RecentlyViewedOut.model_validate(result)

    async def get_recently_viewed(self, user_id: int = None, session_id: str = None, limit: int = 20) -> list[schemas.RecentlyViewedOut]:
        results = await self.repository.get_recently_viewed(user_id, session_id, limit)
        return [schemas.RecentlyViewedOut.model_validate(r) for r in results]

    async def clear_recently_viewed(self, user_id: int = None, session_id: str = None) -> bool:
        return await self.repository.delete_recently_viewed(user_id, session_id)

    async def add_to_compare(self, user_id: int = None, session_id: str = None, product_id: int = None) -> schemas.CompareItemOut:
        compare_list = await self.repository.get_or_create_compare_list(user_id, session_id)
        item = await self.repository.add_to_compare(compare_list.id, product_id)
        await self.db.commit()
        return schemas.CompareItemOut.model_validate(item)

    async def get_compare_list_by_uid(self, uid: str) -> schemas.CompareListOut:
        """Get compare list by uid"""
        compare_list = await self.repository.get_compare_list_by_uid(uid)
        if not compare_list:
            raise NotFoundException("Compare list not found")
        return schemas.CompareListOut.model_validate(compare_list)

    async def get_compare_item_by_uid(self, uid: str) -> schemas.CompareItemOut:
        """Get compare item by uid"""
        item = await self.repository.get_compare_item_by_uid(uid)
        if not item:
            raise NotFoundException("Compare item not found")
        return schemas.CompareItemOut.model_validate(item)

    async def remove_from_compare(self, user_id: int = None, session_id: str = None, product_id: int = None) -> bool:
        compare_list = await self.repository.get_compare_list(user_id, session_id)
        if not compare_list:
            raise NotFoundException("Compare list not found")
        result = await self.repository.remove_from_compare(compare_list.id, product_id)
        await self.db.commit()
        return result

    async def get_compare_list(self, user_id: int = None, session_id: str = None) -> schemas.CompareListOut:
        compare_list = await self.repository.get_compare_list(user_id, session_id)
        if not compare_list:
            compare_list = await self.repository.get_or_create_compare_list(user_id, session_id)
            await self.db.commit()
        return schemas.CompareListOut.model_validate(compare_list)

    async def ask_question(self, user_id: int, product_id: int, question: str) -> schemas.ProductQuestionOut:
        data = {
            "user_id": user_id,
            "product_id": product_id,
            "question": question
        }
        result = await self.repository.create_question(data)
        await self.db.commit()
        return schemas.ProductQuestionOut.model_validate(result)

    async def get_question_by_uid(self, uid: str) -> schemas.ProductQuestionOut:
        """Get product question by uid"""
        result = await self.repository.get_question_by_uid(uid)
        if not result:
            raise NotFoundException("Question not found")
        return schemas.ProductQuestionOut.model_validate(result)

    async def answer_question(self, question_id: int, answer: str, answered_by: int) -> schemas.ProductQuestionOut:
        result = await self.repository.update_question(question_id, {"answer": answer, "answered_by": answered_by})
        if not result:
            raise NotFoundException("Question not found")
        await self.db.commit()
        return schemas.ProductQuestionOut.model_validate(result)

    async def answer_question_by_uid(self, uid: str, answer: str, answered_by: int) -> schemas.ProductQuestionOut:
        """Answer question by uid"""
        question = await self.repository.get_question_by_uid(uid)
        if not question:
            raise NotFoundException("Question not found")
        result = await self.repository.update_question(question.id, {"answer": answer, "answered_by": answered_by})
        if not result:
            raise NotFoundException("Question not found")
        await self.db.commit()
        return schemas.ProductQuestionOut.model_validate(result)

    async def get_product_questions(self, product_id: int, approved_only: bool = True) -> list[schemas.ProductQuestionOut]:
        results = await self.repository.get_product_questions(product_id, approved_only)
        return [schemas.ProductQuestionOut.model_validate(q) for q in results]

    async def notify_when_available(self, product_id: int, email: str, user_id: int = None) -> schemas.ProductNotifyOut:
        existing = await self.repository.get_notify_by_email(product_id, email)
        if existing:
            return schemas.ProductNotifyOut.model_validate(existing)

        data = {
            "product_id": product_id,
            "email": email,
            "user_id": user_id
        }
        result = await self.repository.create_notify(data)
        await self.db.commit()
        return schemas.ProductNotifyOut.model_validate(result)

    async def get_notify_by_uid(self, uid: str) -> schemas.ProductNotifyOut:
        """Get product notification by uid"""
        result = await self.repository.get_notify_by_uid(uid)
        if not result:
            raise NotFoundException("Product notification not found")
        return schemas.ProductNotifyOut.model_validate(result)
