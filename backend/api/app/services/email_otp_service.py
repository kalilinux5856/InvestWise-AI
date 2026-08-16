import hashlib
import secrets
from datetime import UTC, datetime, timedelta
import aiosmtplib
from email.message import EmailMessage
from app.core.config import settings


class EmailOTPService:
    """Handles generation, storage, and delivery of email OTPs."""

    OTP_EXPIRY_MINUTES = 10

    @staticmethod
    def generate_otp() -> str:
        """Generate a secure 6-digit OTP."""
        return f"{secrets.randbelow(1_000_000):06d}"

    @staticmethod
    def hash_otp(otp: str) -> str:
        """Hash OTP before storing it."""
        return hashlib.sha256(otp.encode()).hexdigest()

    @staticmethod
    async def send_otp(
        email: str,
        purpose: str = "verification",
    ) -> str:
        """
        Generate and send an OTP.

        Returns the hashed OTP so AuthService can store it.
        """

        if not settings.smtp_username or not settings.smtp_password:
            raise RuntimeError(
                "Email OTP is not configured. Set SMTP_USERNAME and SMTP_PASSWORD."
            )

        otp = EmailOTPService.generate_otp()
        otp_hash = EmailOTPService.hash_otp(otp)

        message = EmailMessage()
        message["From"] = settings.smtp_username
        message["To"] = email
        message["Subject"] = "InvestWise AI Verification Code"

        message.set_content(
            f"""
InvestWise AI

Your verification code is:

{otp}

This code expires in {EmailOTPService.OTP_EXPIRY_MINUTES} minutes.

Purpose: {purpose}

If you did not request this code, you can safely ignore this email.

— InvestWise AI
"""
        )

        await aiosmtplib.send(
            message,
            hostname=settings.smtp_host,
            port=settings.smtp_port,
            username=settings.smtp_username,
            password=settings.smtp_password,
            start_tls=True,
        )

        return otp_hash

    @staticmethod
    def get_expiry() -> datetime:
        """Return OTP expiry timestamp."""
        return datetime.now(UTC) + timedelta(
            minutes=EmailOTPService.OTP_EXPIRY_MINUTES
        )

    @staticmethod
    def verify_otp(
        otp: str,
        stored_hash: str,
        expires_at: datetime,
    ) -> bool:
        """Verify OTP hash and expiry."""

        # MongoDB may return datetimes without timezone information.
        # Treat naive timestamps as UTC.
        if expires_at.tzinfo is None:
            expires_at = expires_at.replace(tzinfo=UTC)

        if datetime.now(UTC) >= expires_at:
            return False

        return secrets.compare_digest(
            EmailOTPService.hash_otp(otp),
            stored_hash,
        )
