from sqlalchemy.ext.asyncio import AsyncSession
from modules.payments.repository import PaymentRepository
from modules.orders.repository import OrderRepository
from modules.users.repository import UserRepository
from modules.payments.schemas import InitiatePaymentRequest, VerifyPaymentRequest
from core.exceptions import BadRequestException, NotFoundException
from core.config import settings
import hashlib
import hmac
import json
import base64


class PaymentService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.payment_repo = PaymentRepository(db)
        self.order_repo = OrderRepository(db)
        self.user_repo = UserRepository(db)
        self._razorpay_client = None

    def _get_razorpay_client(self):
        """Get or create Razorpay client"""
        if self._razorpay_client is None:
            import razorpay
            # Use test credentials if production credentials not configured
            key_id = settings.RAZORPAY_KEY_ID or "rzp_test_1234567890"
            key_secret = settings.RAZORPAY_KEY_SECRET or "test_secret_1234567890"
            self._razorpay_client = razorpay.Client(auth=(key_id, key_secret))
        return self._razorpay_client

    def _is_test_mode(self) -> bool:
        """Check if Razorpay is in test mode"""
        return not settings.RAZORPAY_KEY_ID or not settings.RAZORPAY_KEY_SECRET or \
               settings.RAZORPAY_KEY_ID == "rzp_test_1234567890" or \
               settings.RAZORPAY_KEY_SECRET == "test_secret_1234567890"

    async def initiate(self, order_id: int, user_id: int, gateway: str = "razorpay") -> dict:
        # Get order
        order = await self.order_repo.get_by_id(order_id)
        if not order:
            raise NotFoundException("Order not found")

        if order.user_id != user_id:
            raise BadRequestException("Order does not belong to user")

        # Check if payment already exists
        existing_payment = await self.payment_repo.get_by_order_id(order_id)
        if existing_payment and existing_payment.status == "success":
            raise BadRequestException("Payment already completed for this order")

        # Get user for customer details
        user = await self.user_repo.get_by_id(user_id)
        if not user:
            raise NotFoundException("User not found")

        # Create payment record
        payment = await self.payment_repo.create_payment(
            order_id=order_id,
            gateway=gateway,
            amount=float(order.total_amount),
        )

        # For razorpay, create order
        if gateway == "razorpay":
            # In test mode with placeholder credentials, generate mock order
            if self._is_test_mode():
                import random
                mock_order_id = f"order_test_{random.randint(100000, 999999)}"
                
                payment.gateway_order_id = mock_order_id
                await self.db.flush()

                return {
                    "success": True,
                    "payment_id": payment.id,
                    "gateway_order_id": mock_order_id,
                    "amount": order.total_amount,
                    "currency": "INR",
                    "key_id": "rzp_test_1234567890",
                    "order_number": order.order_number,
                    "customer_name": f"{user.first_name or ''} {user.last_name or ''}".strip(),
                    "customer_email": user.email,
                    "customer_phone": user.phone or "",
                    "is_test_mode": True,
                }
            
            # Production mode - use real Razorpay API
            try:
                client = self._get_razorpay_client()
                
                razorpay_order = client.order.create({
                    "amount": int(order.total_amount * 100),  # paise
                    "currency": "INR",
                    "receipt": f"order_{order.order_number}",
                    "payment_capture": 1,
                    "notes": {
                        "order_id": str(order_id),
                        "order_number": order.order_number,
                        "user_id": str(user_id),
                    }
                })

                # Update payment with gateway order ID
                payment.gateway_order_id = razorpay_order.get("id")
                await self.db.flush()

                return {
                    "success": True,
                    "payment_id": payment.id,
                    "gateway_order_id": razorpay_order.get("id"),
                    "amount": order.total_amount,
                    "currency": "INR",
                    "key_id": settings.RAZORPAY_KEY_ID,
                    "order_number": order.order_number,
                    "customer_name": f"{user.first_name or ''} {user.last_name or ''}".strip(),
                    "customer_email": user.email,
                    "customer_phone": user.phone or "",
                    "is_test_mode": False,
                }
            except Exception as e:
                raise BadRequestException(f"Failed to initiate payment: {str(e)}")

        return {
            "payment_id": payment.id,
            "amount": order.total_amount,
            "currency": "INR",
        }

    async def verify(self, payload: VerifyPaymentRequest, user_id: int) -> dict:
        # Get payment
        payment = await self.payment_repo.get_by_order_id(payload.order_id)
        if not payment:
            raise NotFoundException("Payment not found")

        # Get order
        order = await self.order_repo.get_by_id(payload.order_id)
        if not order:
            raise NotFoundException("Order not found")

        # Verify based on gateway
        if payload.gateway == "razorpay":
            if not self._verify_razorpay_signature(
                payload.gateway_order_id,
                payload.gateway_payment_id,
                payload.signature,
            ):
                raise BadRequestException("Invalid payment signature")

        # Update payment status
        await self.payment_repo.update_payment_status(
            payment_id=payment.id,
            status="success",
            gateway_payment_id=payload.gateway_payment_id,
            gateway_response={
                "razorpay_order_id": payload.gateway_order_id,
                "razorpay_payment_id": payload.gateway_payment_id,
                "razorpay_signature": payload.signature,
            }
        )

        # Update order payment status
        await self.order_repo.update_payment_status(payload.order_id, "paid")

        return {"message": "Payment verified successfully", "status": "success"}

    async def handle_webhook(self, payload: bytes, signature: str, gateway: str) -> dict:
        """Handle payment gateway webhooks for automatic payment updates"""
        if gateway == "razorpay":
            return await self._handle_razorpay_webhook(payload, signature)
        
        return {"status": "ignored"}

    async def _handle_razorpay_webhook(self, payload: bytes, signature: str) -> dict:
        """Handle Razorpay webhook events"""
        # Verify webhook signature
        if not settings.RAZORPAY_KEY_SECRET and not self._is_test_mode():
            return {"status": "ignored", "reason": "No webhook secret configured"}

        # For test mode, skip signature verification
        if not self._is_test_mode():
            expected_signature = hmac.HMAC(
                settings.RAZORPAY_KEY_SECRET.encode(),
                payload,
                hashlib.sha256
            ).hexdigest()

            if not hmac.compare_digest(expected_signature, signature):
                raise BadRequestException("Invalid webhook signature")

        # Parse webhook payload
        try:
            event_data = json.loads(payload.decode('utf-8'))
        except Exception as e:
            raise BadRequestException(f"Invalid webhook payload: {str(e)}")

        event = event_data.get('event', {})
        entity = event_data.get('payload', {}).get('payment', {}).get('entity', {})
        
        event_type = event.get('event', '')
        payment_id = entity.get('id', '')
        order_id = entity.get('order_id', '')
        amount = entity.get('amount', 0) / 100  # Convert from paise
        status = entity.get('status', '')
        email = entity.get('email', '')
        contact = entity.get('contact', '')
        notes = entity.get('notes', {})

        # Get our internal order from notes
        internal_order_id = notes.get('order_id')
        
        if not internal_order_id:
            return {"status": "ignored", "reason": "No order_id in notes"}

        try:
            internal_order_id = int(internal_order_id)
        except ValueError:
            return {"status": "ignored", "reason": "Invalid order_id"}

        # Get payment record
        payment = await self.payment_repo.get_by_order_id(internal_order_id)
        
        if not payment:
            return {"status": "ignored", "reason": "Payment not found"}

        # Handle different event types
        if event_type == 'payment.captured':
            # Payment successful
            await self.payment_repo.update_payment_status(
                payment_id=payment.id,
                status="success",
                gateway_payment_id=payment_id,
                gateway_response=event_data
            )
            # Update order status
            await self.order_repo.update_payment_status(internal_order_id, "paid")
            
        elif event_type == 'payment.failed':
            # Payment failed
            await self.payment_repo.update_payment_status(
                payment_id=payment.id,
                status="failed",
                gateway_payment_id=payment_id,
                gateway_response=event_data
            )
            
        elif event_type == 'payment.refunded':
            # Payment refunded
            await self.payment_repo.update_payment_status(
                payment_id=payment.id,
                status="refunded",
                gateway_payment_id=payment_id,
                gateway_response=event_data
            )

        return {"status": "processed", "event": event_type}

    async def initiate_refund(self, payment_id: int, user_id: int, amount: float = None, reason: str = None) -> dict:
        # Get payment
        payment = await self.payment_repo.get_by_id(payment_id)
        if not payment:
            raise NotFoundException("Payment not found")

        if payment.status != "success":
            raise BadRequestException("Payment not completed")

        # Get order to verify ownership
        order = await self.order_repo.get_by_id(payment.order_id)
        if not order or order.user_id != user_id:
            raise BadRequestException("Payment does not belong to user")

        refund_amount = amount or float(payment.amount)

        # Create refund
        refund = await self.payment_repo.create_refund(
            payment_id=payment_id,
            amount=refund_amount,
            reason=reason,
        )

        # Process refund based on gateway
        if payment.gateway == "razorpay":
            try:
                client = self._get_razorpay_client()

                razorpay_refund = client.payment.refund(
                    payment.gateway_payment_id,
                    {"amount": int(refund_amount * 100)}
                )

                await self.payment_repo.update_refund_status(
                    refund_id=refund.id,
                    status="processed",
                    gateway_refund_id=razorpay_refund.get("id"),
                )

                # Update payment status
                await self.payment_repo.update_payment_status(payment_id, "refunded")

            except Exception as e:
                await self.payment_repo.update_refund_status(refund_id=refund.id, status="failed")
                raise BadRequestException(f"Refund failed: {str(e)}")

        return {"message": "Refund initiated successfully", "refund_id": refund.id}

    def _verify_razorpay_signature(self, order_id: str, payment_id: str, signature: str) -> bool:
        # In test mode, accept any valid signature format
        if self._is_test_mode():
            return signature is not None and len(signature) > 0
            
        if not settings.RAZORPAY_KEY_SECRET:
            return True  # Skip verification in development

        try:
            client = self._get_razorpay_client()
            client.utility.verify_payment_signature({
                "razorpay_order_id": order_id,
                "razorpay_payment_id": payment_id,
                "razorpay_signature": signature,
            })
            return True
        except Exception:
            return False

    async def get_payment_status(self, order_id: int) -> dict:
        """Get payment status for an order"""
        payment = await self.payment_repo.get_by_order_id(order_id)
        if not payment:
            raise NotFoundException("Payment not found")

        order = await self.order_repo.get_by_id(order_id)
        if not order:
            raise NotFoundException("Order not found")

        return {
            "order_id": order_id,
            "order_number": order.order_number,
            "payment_id": payment.id,
            "gateway_payment_id": payment.gateway_payment_id,
            "gateway_order_id": payment.gateway_order_id,
            "amount": float(payment.amount),
            "currency": payment.currency,
            "status": payment.status.value,
            "gateway": payment.gateway.value,
            "paid_at": payment.paid_at,
            "created_at": payment.created_at,
        }

    async def get_payment_by_uid(self, uid: str) -> dict:
        """Get payment by uid"""
        payment = await self.payment_repo.get_by_uid(uid)
        if not payment:
            raise NotFoundException("Payment not found")

        order = await self.order_repo.get_by_id(payment.order_id)
        if not order:
            raise NotFoundException("Order not found")

        return {
            "order_id": payment.order_id,
            "order_number": order.order_number,
            "payment_id": payment.id,
            "gateway_payment_id": payment.gateway_payment_id,
            "gateway_order_id": payment.gateway_order_id,
            "amount": float(payment.amount),
            "currency": payment.currency,
            "status": payment.status.value,
            "gateway": payment.gateway.value,
            "paid_at": payment.paid_at,
            "created_at": payment.created_at,
        }

    async def initiate_refund_by_uid(self, uid: str, user_id: int, amount: float = None, reason: str = None) -> dict:
        """Initiate refund by payment uid"""
        payment = await self.payment_repo.get_by_uid(uid)
        if not payment:
            raise NotFoundException("Payment not found")

        if payment.status != "success":
            raise BadRequestException("Payment not completed")

        # Get order to verify ownership
        order = await self.order_repo.get_by_id(payment.order_id)
        if not order or order.user_id != user_id:
            raise BadRequestException("Payment does not belong to user")

        refund_amount = amount or float(payment.amount)

        # Create refund
        refund = await self.payment_repo.create_refund(
            payment_id=payment.id,
            amount=refund_amount,
            reason=reason,
        )

        # Process refund based on gateway
        if payment.gateway == "razorpay":
            try:
                client = self._get_razorpay_client()

                razorpay_refund = client.payment.refund(
                    payment.gateway_payment_id,
                    {"amount": int(refund_amount * 100)}
                )

                await self.payment_repo.update_refund_status(
                    refund_id=refund.id,
                    status="processed",
                    gateway_refund_id=razorpay_refund.get("id"),
                )

                # Update payment status
                await self.payment_repo.update_payment_status(payment.id, "refunded")

            except Exception as e:
                await self.payment_repo.update_refund_status(refund_id=refund.id, status="failed")
                raise BadRequestException(f"Refund failed: {str(e)}")

        return {"message": "Refund initiated successfully", "refund_id": refund.id}