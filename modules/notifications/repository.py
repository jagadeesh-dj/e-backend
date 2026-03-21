from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from modules.notifications.models import Notification, NotificationPreference, Subscriber
from datetime import datetime


class NotificationRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_by_uid(self, uid: str) -> Notification | None:
        result = await self.db.execute(
            select(Notification).where(Notification.uid == uid)
        )
        return result.scalar_one_or_none()

    async def create_notification(self, data: dict) -> Notification:
        notification = Notification(**data)
        self.db.add(notification)
        await self.db.flush()
        return notification

    async def get_by_id(self, notification_id: int) -> Notification | None:
        result = await self.db.execute(
            select(Notification).where(Notification.id == notification_id)
        )
        return result.scalar_one_or_none()

    async def get_user_notifications(self, user_id: int, unread_only: bool = False, limit: int = 50) -> list[Notification]:
        query = select(Notification).where(Notification.user_id == user_id)
        if unread_only:
            query = query.where(Notification.is_read == False)
        query = query.order_by(Notification.created_at.desc()).limit(limit)
        result = await self.db.execute(query)
        return list(result.scalars().all())

    async def get_unread_count(self, user_id: int) -> int:
        result = await self.db.execute(
            select(func.count(Notification.id)).where(
                Notification.user_id == user_id,
                Notification.is_read == False
            )
        )
        return result.scalar() or 0

    async def mark_as_read(self, notification_id: int) -> Notification | None:
        notification = await self.get_by_id(notification_id)
        if notification:
            notification.is_read = True
            notification.read_at = datetime.utcnow().isoformat()
            await self.db.flush()
        return notification

    async def mark_all_as_read(self, user_id: int) -> bool:
        result = await self.db.execute(
            select(Notification).where(
                Notification.user_id == user_id,
                Notification.is_read == False
            )
        )
        notifications = result.scalars().all()
        for n in notifications:
            n.is_read = True
            n.read_at = datetime.utcnow().isoformat()
        await self.db.flush()
        return True

    async def delete_notification(self, notification_id: int) -> bool:
        notification = await self.get_by_id(notification_id)
        if notification:
            await self.db.delete(notification)
            await self.db.flush()
            return True
        return False

    async def get_preference(self, user_id: int) -> NotificationPreference | None:
        result = await self.db.execute(
            select(NotificationPreference).where(NotificationPreference.user_id == user_id)
        )
        return result.scalar_one_or_none()

    async def create_preference(self, data: dict) -> NotificationPreference:
        pref = NotificationPreference(**data)
        self.db.add(pref)
        await self.db.flush()
        return pref

    async def update_preference(self, user_id: int, data: dict) -> NotificationPreference | None:
        pref = await self.get_preference(user_id)
        if pref:
            for key, value in data.items():
                setattr(pref, key, value)
            await self.db.flush()
        return pref

    async def subscribe(self, data: dict) -> Subscriber:
        existing = await self.db.execute(
            select(Subscriber).where(Subscriber.email == data.get("email"))
        )
        subscriber = existing.scalar_one_or_none()
        
        if subscriber:
            subscriber.is_active = True
            await self.db.flush()
            return subscriber
        
        subscriber = Subscriber(
            email=data["email"],
            name=data.get("name"),
            subscribed_at=datetime.utcnow().isoformat()
        )
        self.db.add(subscriber)
        await self.db.flush()
        return subscriber

    async def unsubscribe(self, email: str) -> bool:
        result = await self.db.execute(
            select(Subscriber).where(Subscriber.email == email)
        )
        subscriber = result.scalar_one_or_none()
        if subscriber:
            subscriber.is_active = False
            subscriber.unsubscribed_at = datetime.utcnow().isoformat()
            await self.db.flush()
            return True
        return False

    async def get_preference_by_uid(self, uid: str) -> NotificationPreference | None:
        result = await self.db.execute(
            select(NotificationPreference).where(NotificationPreference.uid == uid)
        )
        return result.scalar_one_or_none()

    async def get_subscriber_by_uid(self, uid: str) -> Subscriber | None:
        result = await self.db.execute(
            select(Subscriber).where(Subscriber.uid == uid)
        )
        return result.scalar_one_or_none()
