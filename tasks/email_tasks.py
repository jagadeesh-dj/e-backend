from tasks.celery_app import celery_app
from utils.email import email_sender
import structlog

logger = structlog.get_logger()


@celery_app.task(bind=True, max_retries=3, default_retry_delay=60)
def send_order_confirmation_email(self, order_id: int, email: str, order_number: str, total_amount: float):
    """Send order confirmation email"""
    try:
        success = email_sender.send_order_confirmation(email, order_number, total_amount)
        if success:
            logger.info("Order confirmation email sent", order_id=order_id, email=email)
        else:
            logger.warning("Failed to send order confirmation email", order_id=order_id)
    except Exception as exc:
        logger.error("Error sending order confirmation email", order_id=order_id, error=str(exc))
        raise self.retry(exc=exc)


@celery_app.task(bind=True, max_retries=3, default_retry_delay=60)
def send_welcome_email(self, email: str, first_name: str):
    """Send welcome email to new user"""
    try:
        success = email_sender.send_welcome_email(email, first_name)
        if success:
            logger.info("Welcome email sent", email=email)
    except Exception as exc:
        logger.error("Error sending welcome email", email=email, error=str(exc))
        raise self.retry(exc=exc)


@celery_app.task(bind=True, max_retries=3, default_retry_delay=60)
def send_password_reset_email(self, email: str, reset_token: str):
    """Send password reset email"""
    try:
        success = email_sender.send_password_reset_email(email, reset_token)
        if success:
            logger.info("Password reset email sent", email=email)
    except Exception as exc:
        logger.error("Error sending password reset email", email=email, error=str(exc))
        raise self.retry(exc=exc)


@celery_app.task(bind=True, max_retries=3, default_retry_delay=60)
def send_shipping_notification(self, email: str, order_number: str, tracking_number: str):
    """Send shipping notification email"""
    try:
        success = email_sender.send_shipping_notification(email, order_number, tracking_number)
        if success:
            logger.info("Shipping notification sent", order_number=order_number)
    except Exception as exc:
        logger.error("Error sending shipping notification", order_number=order_number, error=str(exc))
        raise self.retry(exc=exc)


@celery_app.task
def send_admin_alert(subject: str, body: str):
    """Send alert to admin"""
    try:
        email_sender.send_admin_alert(subject, body)
    except Exception as exc:
        logger.error("Error sending admin alert", error=str(exc))