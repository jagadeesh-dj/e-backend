from sqlalchemy import select, and_
from sqlalchemy.ext.asyncio import AsyncSession
from modules.payments.models import Payment, Refund
from datetime import datetime


class PaymentRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_by_id(self, payment_id: int) -> Payment | None:
        result = await self.db.execute(
            select(Payment).where(Payment.id == payment_id)
        )
        return result.scalar_one_or_none()

    async def get_by_uid(self, uid: str) -> Payment | None:
        result = await self.db.execute(
            select(Payment).where(Payment.uid == uid)
        )
        return result.scalar_one_or_none()

    async def get_by_order_id(self, order_id: int) -> Payment | None:
        result = await self.db.execute(
            select(Payment).where(Payment.order_id == order_id)
        )
        return result.scalars().first()

    async def get_by_gateway_payment_id(self, gateway_payment_id: str) -> Payment | None:
        result = await self.db.execute(
            select(Payment).where(Payment.gateway_payment_id == gateway_payment_id)
        )
        return result.scalar_one_or_none()

    async def create_payment(
        self,
        order_id: int,
        gateway: str,
        amount: float,
        gateway_order_id: str = None,
    ) -> Payment:
        payment = Payment(
            order_id=order_id,
            gateway=gateway,
            amount=amount,
            gateway_order_id=gateway_order_id,
        )
        self.db.add(payment)
        await self.db.flush()
        return payment

    async def update_payment_status(
        self,
        payment_id: int,
        status: str,
        gateway_payment_id: str = None,
        gateway_response: dict = None,
    ) -> Payment | None:
        payment = await self.get_by_id(payment_id)
        if payment:
            payment.status = status
            if gateway_payment_id:
                payment.gateway_payment_id = gateway_payment_id
            if gateway_response:
                payment.gateway_response = gateway_response
            if status == "success":
                payment.paid_at = datetime.utcnow().isoformat()
            await self.db.flush()
        return payment

    async def create_refund(
        self,
        payment_id: int,
        amount: float,
        reason: str = None,
    ) -> Refund:
        refund = Refund(
            payment_id=payment_id,
            amount=amount,
            reason=reason,
        )
        self.db.add(refund)
        await self.db.flush()
        return refund

    async def update_refund_status(
        self,
        refund_id: int,
        status: str,
        gateway_refund_id: str = None,
    ) -> Refund | None:
        result = await self.db.execute(
            select(Refund).where(Refund.id == refund_id)
        )
        refund = result.scalar_one_or_none()
        if refund:
            refund.status = status
            if gateway_refund_id:
                refund.gateway_refund_id = gateway_refund_id
            if status == "processed":
                refund.processed_at = datetime.utcnow().isoformat()
            await self.db.flush()
        return refund

    async def get_refund_by_uid(self, uid: str) -> Refund | None:
        result = await self.db.execute(
            select(Refund).where(Refund.uid == uid)
        )
        return result.scalar_one_or_none()