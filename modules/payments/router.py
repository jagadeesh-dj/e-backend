from fastapi import APIRouter, Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession
from db.session import get_db
from modules.payments.service import PaymentService
from modules.payments.schemas import InitiatePaymentRequest, VerifyPaymentRequest, RefundCreate, RefundOut
from dependencies import get_current_user, get_current_superadmin
from core.responses import success_response

router = APIRouter(prefix="/payments", tags=["Payments"])


@router.post("/initiate")
async def initiate_payment(
    payload: InitiatePaymentRequest,
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Initiate a payment for an order"""
    result = await PaymentService(db).initiate(payload.order_id, current_user.id, payload.gateway)
    return success_response(data=result, message="Payment initiated successfully")


@router.post("/verify")
async def verify_payment(
    payload: VerifyPaymentRequest,
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Verify a payment after completion"""
    result = await PaymentService(db).verify(payload, current_user.id)
    return success_response(data=result, message="Payment verified successfully")


@router.get("/status/{order_id}")
async def get_payment_status(
    order_id: int,
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get payment status for an order"""
    result = await PaymentService(db).get_payment_status(order_id)
    return success_response(data=result, message="Payment status retrieved successfully")


@router.get("/uid/{uid}")
async def get_payment_by_uid(
    uid: str,
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get payment by uid"""
    result = await PaymentService(db).get_by_uid(uid)
    return success_response(data=result, message="Payment retrieved successfully")


@router.post("/webhook/razorpay")
async def razorpay_webhook(request: Request, db: AsyncSession = Depends(get_db)):
    """Handle Razorpay webhook events for automatic payment updates"""
    payload = await request.body()
    signature = request.headers.get("X-Razorpay-Signature", "")
    result = await PaymentService(db).handle_webhook(payload, signature, "razorpay")
    return success_response(data=result, message="Webhook processed successfully")


@router.post("/refund/{payment_id}")
async def refund_payment(
    payment_id: int,
    refund: RefundCreate,
    current_user=Depends(get_current_superadmin),
    db: AsyncSession = Depends(get_db)
):
    """Initiate a refund for a payment"""
    result = await PaymentService(db).initiate_refund(
        payment_id, current_user.id, refund.amount, refund.reason
    )
    return success_response(data=result, message="Refund initiated successfully")