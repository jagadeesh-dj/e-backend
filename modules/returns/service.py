from sqlalchemy.ext.asyncio import AsyncSession
from modules.returns.repository import ReturnRepository
from modules.returns import schemas
from core.exceptions import NotFoundException, ConflictException
import uuid
from datetime import datetime


class ReturnService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.repository = ReturnRepository(db)

    async def create_return_request(self, user_id: int, data: schemas.ReturnRequestCreate) -> schemas.ReturnRequestOut:
        return_number = f"RET-{uuid.uuid4().hex[:8].upper()}"

        total_refund = sum(item.total_amount for item in data.items)

        return_data = {
            "return_number": return_number,
            "order_id": data.order_id,
            "user_id": user_id,
            "reason": data.reason,
            "description": data.description,
            "pickup_address": data.pickup_address,
            "pickup_date": data.pickup_date,
            "pickup_time_slot": data.pickup_time_slot,
            "refund_amount": total_refund,
        }

        return_request = await self.repository.create(return_data)

        for item in data.items:
            item_data = item.model_dump()
            item_data["return_request_id"] = return_request.id
            await self.repository.create_item(item_data)

        await self.db.commit()
        return await self.get_return_request(return_request.id)

    async def get_return_request(self, return_id: int) -> schemas.ReturnRequestOut:
        return_request = await self.repository.get_by_id(return_id)
        if not return_request:
            raise NotFoundException("Return request not found")
        return schemas.ReturnRequestOut.model_validate(return_request)

    async def get_return_by_uid(self, uid: str) -> schemas.ReturnRequestOut:
        """Get return request by uid"""
        return_request = await self.repository.get_by_uid(uid)
        if not return_request:
            raise NotFoundException("Return request not found")
        return schemas.ReturnRequestOut.model_validate(return_request)

    async def get_return_by_number(self, return_number: str) -> schemas.ReturnRequestOut:
        return_request = await self.repository.get_by_number(return_number)
        if not return_request:
            raise NotFoundException("Return request not found")
        return schemas.ReturnRequestOut.model_validate(return_request)

    async def get_user_returns(self, user_id: int) -> list[schemas.ReturnRequestOut]:
        returns = await self.repository.get_by_user(user_id)
        return [schemas.ReturnRequestOut.model_validate(r) for r in returns]

    async def get_order_returns(self, order_id: int) -> list[schemas.ReturnRequestOut]:
        returns = await self.repository.get_by_order(order_id)
        return [schemas.ReturnRequestOut.model_validate(r) for r in returns]

    async def get_all_returns(self, status: str = None) -> list[schemas.ReturnRequestOut]:
        returns = await self.repository.get_all(status)
        return [schemas.ReturnRequestOut.model_validate(r) for r in returns]

    async def update_return_status(self, return_id: int, status: str, admin_notes: str = None) -> schemas.ReturnRequestOut:
        update_data = {"status": status}
        if admin_notes:
            update_data["admin_notes"] = admin_notes

        return_request = await self.repository.update(return_id, update_data)
        if not return_request:
            raise NotFoundException("Return request not found")

        await self.db.commit()
        return schemas.ReturnRequestOut.model_validate(return_request)

    async def update_return_status_by_uid(self, uid: str, status: str, admin_notes: str = None) -> schemas.ReturnRequestOut:
        """Update return request status by uid"""
        return_request = await self.repository.get_by_uid(uid)
        if not return_request:
            raise NotFoundException("Return request not found")
        
        update_data = {"status": status}
        if admin_notes:
            update_data["admin_notes"] = admin_notes

        updated = await self.repository.update(return_request.id, update_data)
        if not updated:
            raise NotFoundException("Return request not found")

        await self.db.commit()
        return schemas.ReturnRequestOut.model_validate(updated)

    async def schedule_pickup(self, return_id: int, pickup_date: str, pickup_time_slot: str) -> schemas.ReturnRequestOut:
        return_request = await self.repository.update(
            return_id, 
            {
                "pickup_date": pickup_date,
                "pickup_time_slot": pickup_time_slot,
                "status": "pickup_scheduled"
            }
        )
        if not return_request:
            raise NotFoundException("Return request not found")
        
        await self.db.commit()
        return schemas.ReturnRequestOut.model_validate(return_request)

    async def initiate_refund(self, return_id: int, refund_method: str, refund_reference: str) -> schemas.ReturnRequestOut:
        return_request = await self.repository.update(
            return_id,
            {
                "refund_method": refund_method,
                "refund_reference": refund_reference,
                "status": "refund_initiated"
            }
        )
        if not return_request:
            raise NotFoundException("Return request not found")
        
        await self.db.commit()
        return schemas.ReturnRequestOut.model_validate(return_request)

    async def complete_return(self, return_id: int) -> schemas.ReturnRequestOut:
        return_request = await self.repository.update(
            return_id,
            {"status": "completed"}
        )
        if not return_request:
            raise NotFoundException("Return request not found")
        
        await self.db.commit()
        return schemas.ReturnRequestOut.model_validate(return_request)

    async def cancel_return(self, return_id: int) -> schemas.ReturnRequestOut:
        return_request = await self.repository.update(
            return_id,
            {"status": "cancelled"}
        )
        if not return_request:
            raise NotFoundException("Return request not found")
        
        await self.db.commit()
        return schemas.ReturnRequestOut.model_validate(return_request)
