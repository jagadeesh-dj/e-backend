import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import Optional
from core.config import settings
import structlog

logger = structlog.get_logger()


class EmailSender:
    """Email sender utility for transactional emails"""
    
    def __init__(self):
        self.enabled = bool(settings.SMTP_USER and settings.SMTP_PASSWORD)
        self.host = settings.SMTP_HOST
        self.port = settings.SMTP_PORT
        self.username = settings.SMTP_USER
        self.password = settings.SMTP_PASSWORD
        self.from_email = settings.EMAIL_FROM
    
    def _create_message(self, to_email: str, subject: str, body: str, html: str = None) -> MIMEMultipart:
        """Create email message"""
        msg = MIMEMultipart("alternative")
        msg["From"] = self.from_email
        msg["To"] = to_email
        msg["Subject"] = subject
        
        # Add plain text version
        msg.attach(MIMEText(body, "plain"))
        
        # Add HTML version if provided
        if html:
            msg.attach(MIMEText(html, "html"))
        
        return msg
    
    def _send(self, to_email: str, subject: str, body: str, html: str = None) -> bool:
        """Send email via SMTP"""
        if not self.enabled:
            logger.warning("Email sending disabled", to=to_email, subject=subject)
            return False
        
        try:
            msg = self._create_message(to_email, subject, body, html)
            
            with smtplib.SMTP(self.host, self.port) as server:
                server.starttls()
                server.login(self.username, self.password)
                server.send_message(msg)
            
            logger.info("Email sent successfully", to=to_email, subject=subject)
            return True
            
        except Exception as e:
            logger.error("Failed to send email", to=to_email, subject=subject, error=str(e))
            return False
    
    def send_welcome_email(self, email: str, first_name: str) -> bool:
        """Send welcome email to new user"""
        subject = f"Welcome to {settings.APP_NAME}!"
        body = f"""
        Hi {first_name},
        
        Welcome to {settings.APP_NAME}! We're excited to have you on board.
        
        Start shopping today and discover amazing products at great prices.
        
        Best regards,
        The {settings.APP_NAME} Team
        """
        
        html = f"""
        <html>
            <body>
                <h2>Welcome to {settings.APP_NAME}!</h2>
                <p>Hi {first_name},</p>
                <p>Welcome to {settings.APP_NAME}! We're excited to have you on board.</p>
                <p>Start shopping today and discover amazing products at great prices.</p>
                <p>Best regards,<br>The {settings.APP_NAME} Team</p>
            </body>
        </html>
        """
        
        return self._send(email, subject, body, html)
    
    def send_order_confirmation(self, email: str, order_number: str, total_amount: float) -> bool:
        """Send order confirmation email"""
        subject = f"Order Confirmation - {order_number}"
        body = f"""
        Thank you for your order!
        
        Order Number: {order_number}
        Total Amount: ₹{total_amount}
        
        We'll notify you once your order is shipped.
        
        Best regards,
        The {settings.APP_NAME} Team
        """
        
        return self._send(email, subject, body)
    
    def send_password_reset_email(self, email: str, reset_token: str) -> bool:
        """Send password reset email"""
        subject = "Password Reset Request"
        body = f"""
        You requested a password reset.
        
        Use the following token to reset your password:
        {reset_token}
        
        This token expires in 30 minutes.
        
        If you didn't request this, please ignore this email.
        
        Best regards,
        The {settings.APP_NAME} Team
        """
        
        return self._send(email, subject, body)
    
    def send_shipping_notification(self, email: str, order_number: str, tracking_number: str) -> bool:
        """Send shipping notification"""
        subject = f"Your Order Has Been Shipped - {order_number}"
        body = f"""
        Great news! Your order has been shipped.
        
        Order Number: {order_number}
        Tracking Number: {tracking_number}
        
        Track your package using the tracking number above.
        
        Best regards,
        The {settings.APP_NAME} Team
        """
        
        return self._send(email, subject, body)
    
    def send_admin_alert(self, subject: str, body: str) -> bool:
        """Send alert email to admin"""
        if not self.enabled:
            return False
            
        admin_email = settings.EMAIL_FROM
        return self._send(admin_email, f"[ALERT] {subject}", body)


email_sender = EmailSender()
