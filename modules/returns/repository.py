from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from modules.returns.models import ReturnRequest, ReturnItem


class ReturnRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_by_id(self, return_id: int) -> ReturnRequest | None:
        result = await self.db.execute(
            select(ReturnRequest).where(ReturnRequest.id == return_id)
        )
        return result.scalar_one_or_none()

    async def get_by_uid(self, uid: str) -> ReturnRequest | None:
        result = await self.db.execute(
            select(ReturnRequest).where(ReturnRequest.uid == uid)
        )
        return result.scalar_one_or_none()

    async def get_by_number(self, return_number: str) -> ReturnRequest | None:
        result = await self.db.execute(
            select(ReturnRequest).where(ReturnRequest.return_number == return_number)
        )
        return result.scalar_one_or_none()

    async def get_by_user(self, user_id: int) -> list[ReturnRequest]:
        result = await self.db.execute(
            select(ReturnRequest)
            .where(ReturnRequest.user_id == user_id)
            .order_by(ReturnRequest.created_at.desc())
        )
        return list(result.scalars().all())

    async def get_by_order(self, order_id: int) -> list[ReturnRequest]:
        result = await self.db.execute(
            select(ReturnRequest)
            .where(ReturnRequest.order_id == order_id)
            .order_by(ReturnRequest.created_at.desc())
        )
        return list(result.scalars().all())

    async def get_all(self, status: str = None) -> list[ReturnRequest]:
        query = select(ReturnRequest).order_by(ReturnRequest.created_at.desc())
        if status:
            query = query.where(ReturnRequest.status == status)
        result = await self.db.execute(query)
        return list(result.scalars().all())

    async def create(self, return_data: dict) -> ReturnRequest:
        return_request = ReturnRequest(**return_data)
        self.db.add(return_request)
        await self.db.flush()
        return return_request

    async def update(self, return_id: int, return_data: dict) -> ReturnRequest | None:
        return_request = await self.get_by_id(return_id)
        if return_request:
            for key, value in return_data.items():
                setattr(return_request, key, value)
            await self.db.flush()
        return return_request

    async def delete(self, return_id: int) -> bool:
        return_request = await self.get_by_id(return_id)
        if return_request:
            await self.db.delete(return_request)
            await self.db.flush()
            return True
        return False

    async def get_item_by_id(self, item_id: int) -> ReturnItem | None:
        result = await self.db.execute(
            select(ReturnItem).where(ReturnItem.id == item_id)
        )
        return result.scalar_one_or_none()

    async def get_items_by_return(self, return_id: int) -> list[ReturnItem]:
        result = await self.db.execute(
            select(ReturnItem).where(ReturnItem.return_request_id == return_id)
        )
        return list(result.scalars().all())

    async def create_item(self, item_data: dict) -> ReturnItem:
        item = ReturnItem(**item_data)
        self.db.add(item)
        await self.db.flush()
        return item

    async def get_item_by_uid(self, uid: str) -> ReturnItem | None:
        result = await self.db.execute(
            select(ReturnItem).where(ReturnItem.uid == uid)
        )
        return result.scalar_one_or_none()
