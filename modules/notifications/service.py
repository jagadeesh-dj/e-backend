from sqlalchemy.ext.asyncio import AsyncSession
from modules.notifications.repository import NotificationRepository
from modules.notifications import schemas
from core.exceptions import NotFoundException
from datetime import datetime


class NotificationService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.repository = NotificationRepository(db)

    async def create_notification(self, user_id: int, type: str, title: str, message: str, data: dict = None) -> schemas.NotificationOut:
        notification_data = {
            "user_id": user_id,
            "type": type,
            "title": title,
            "message": message,
            "data": data
        }
        result = await self.repository.create_notification(notification_data)
        await self.db.commit()
        return schemas.NotificationOut.model_validate(result)

    async def get_by_uid(self, uid: str, user_id: int) -> schemas.NotificationOut:
        """Get notification by uid"""
        notification = await self.repository.get_by_uid(uid)
        if not notification or notification.user_id != user_id:
            raise NotFoundException("Notification not found")
        return schemas.NotificationOut.model_validate(notification)

    async def get_user_notifications(self, user_id: int, unread_only: bool = False, limit: int = 50) -> list[schemas.NotificationOut]:
        results = await self.repository.get_user_notifications(user_id, unread_only, limit)
        return [schemas.NotificationOut.model_validate(n) for n in results]

    async def get_unread_count(self, user_id: int) -> int:
        return await self.repository.get_unread_count(user_id)

    async def mark_as_read(self, notification_id: int, user_id: int) -> schemas.NotificationOut:
        notification = await self.repository.get_by_id(notification_id)
        if not notification or notification.user_id != user_id:
            raise NotFoundException("Notification not found")

        result = await self.repository.mark_as_read(notification_id)
        await self.db.commit()
        return schemas.NotificationOut.model_validate(result)

    async def mark_as_read_by_uid(self, uid: str, user_id: int) -> schemas.NotificationOut:
        """Mark notification as read by uid"""
        notification = await self.repository.get_by_uid(uid)
        if not notification or notification.user_id != user_id:
            raise NotFoundException("Notification not found")

        result = await self.repository.mark_as_read(notification.id)
        await self.db.commit()
        return schemas.NotificationOut.model_validate(result)

    async def mark_all_as_read(self, user_id: int) -> bool:
        result = await self.repository.mark_all_as_read(user_id)
        await self.db.commit()
        return result

    async def delete_notification(self, notification_id: int, user_id: int) -> bool:
        notification = await self.repository.get_by_id(notification_id)
        if not notification or notification.user_id != user_id:
            raise NotFoundException("Notification not found")

        result = await self.repository.delete_notification(notification_id)
        await self.db.commit()
        return result

    async def delete_notification_by_uid(self, uid: str, user_id: int) -> bool:
        """Delete notification by uid"""
        notification = await self.repository.get_by_uid(uid)
        if not notification or notification.user_id != user_id:
            raise NotFoundException("Notification not found")

        result = await self.repository.delete_notification(notification.id)
        await self.db.commit()
        return result

    async def get_preferences(self, user_id: int) -> schemas.NotificationPreferenceOut:
        pref = await self.repository.get_preference(user_id)
        if not pref:
            pref = await self.repository.create_preference({"user_id": user_id})
            await self.db.commit()
        return schemas.NotificationPreferenceOut.model_validate(pref)

    async def get_preference_by_uid(self, uid: str) -> schemas.NotificationPreferenceOut:
        """Get notification preference by uid"""
        pref = await self.repository.get_preference_by_uid(uid)
        if not pref:
            raise NotFoundException("Notification preference not found")
        return schemas.NotificationPreferenceOut.model_validate(pref)

    async def update_preferences(self, user_id: int, data: dict) -> schemas.NotificationPreferenceOut:
        pref = await self.repository.get_preference(user_id)
        if not pref:
            data["user_id"] = user_id
            pref = await self.repository.create_preference(data)
        else:
            pref = await self.repository.update_preference(user_id, data)

        await self.db.commit()
        return schemas.NotificationPreferenceOut.model_validate(pref)

    async def subscribe(self, email: str, name: str = None) -> schemas.SubscriberOut:
        result = await self.repository.subscribe({"email": email, "name": name})
        await self.db.commit()
        return schemas.SubscriberOut.model_validate(result)

    async def unsubscribe(self, email: str) -> bool:
        result = await self.repository.unsubscribe(email)
        await self.db.commit()
        return result

    async def get_subscriber_by_uid(self, uid: str) -> schemas.SubscriberOut:
        """Get subscriber by uid"""
        subscriber = await self.repository.get_subscriber_by_uid(uid)
        if not subscriber:
            raise NotFoundException("Subscriber not found")
        return schemas.SubscriberOut.model_validate(subscriber)
