from datetime import UTC, datetime

from app.core.jwt import (
    create_access_token,
    create_google_challenge_token,
    create_login_challenge_token,
    create_refresh_token,
    decode_token,
)
from app.core.logging import app_logger
from app.core.password import (
    hash_password,
    verify_password,
)
from app.models.user import User
from app.repositories.user_repository import UserRepository
from app.schemas.auth import (
    LoginRequest,
    RegisterRequest,
    ResendEmailVerificationRequest,
)
from app.services.email_otp_service import EmailOTPService


class AuthService:
    # ============================================================
    # GOOGLE
    # ============================================================

    @staticmethod
    async def begin_google_login(
        email: str,
        full_name: str,
        subject: str,
    ) -> str:
        user = await UserRepository.get_by_email(email)

        if user is None:
            display_name = (
                full_name or email.split("@", maxsplit=1)[0]
            ).strip()

            user = User(
                full_name=(
                    display_name if len(display_name) >= 2 else "Google user"
                )[:100],
                email=email,
                google_subject=subject,
            )

            await UserRepository.create(user)

        elif user.google_subject and user.google_subject != subject:
            raise ValueError(
                "This email is linked to a different Google account"
            )

        elif not user.google_subject:
            user.google_subject = subject
            await user.save()

        return create_google_challenge_token(str(user.id))

    # ============================================================
    # REGISTRATION
    # ============================================================

    @staticmethod
    async def register_user(
        data: RegisterRequest,
    ) -> User:
        existing_user = await UserRepository.get_by_email(data.email)

        if existing_user:
            if existing_user.is_verified:
                raise ValueError("Email already registered")

            phone_owner = await UserRepository.get_by_phone(
                data.phone_number,
            )
            if phone_owner and phone_owner.id != existing_user.id:
                raise ValueError("Phone number already registered")

            existing_user.password_hash = hash_password(data.password)
            existing_user.full_name = data.full_name
            existing_user.phone_number = data.phone_number

            otp_hash = await EmailOTPService.send_otp(
                str(existing_user.email),
                purpose="registration",
            )

            existing_user.otp_hash = otp_hash
            existing_user.otp_expires_at = EmailOTPService.get_expiry()
            existing_user.otp_purpose = "registration"
            existing_user.updated_at = datetime.now(UTC)

            await existing_user.save()

            return existing_user

        existing_phone = await UserRepository.get_by_phone(data.phone_number)
        if existing_phone:
            raise ValueError("Phone number already registered")

        user = User(
            full_name=data.full_name,
            email=data.email,
            phone_number=data.phone_number,
            password_hash=hash_password(data.password),
        )

        otp_hash = await EmailOTPService.send_otp(
            str(user.email),
            purpose="registration",
        )

        user.otp_hash = otp_hash
        user.otp_expires_at = EmailOTPService.get_expiry()
        user.otp_purpose = "registration"

        await UserRepository.create(user)

        app_logger.info(f"New user registered: {user.email}")

        return user

    # ============================================================
    # EMAIL VERIFICATION
    # ============================================================

    @staticmethod
    async def verify_email(
        email: str,
        code: str,
    ) -> None:
        user = await UserRepository.get_by_email(email)

        if user is None:
            raise ValueError("Account not found")

        if user.is_verified:
            raise ValueError("Email is already verified")

        if not user.otp_hash or not user.otp_expires_at:
            raise ValueError("No verification code is available")

        if user.otp_purpose != "registration":
            raise ValueError("Invalid verification code")

        valid = EmailOTPService.verify_otp(
            code,
            user.otp_hash,
            user.otp_expires_at,
        )

        if not valid:
            raise ValueError("Invalid or expired verification code")

        user.is_verified = True
        user.otp_hash = None
        user.otp_expires_at = None
        user.otp_purpose = None
        user.updated_at = datetime.now(UTC)

        await user.save()

    # ============================================================
    # RESEND REGISTRATION OTP
    # ============================================================

    @staticmethod
    async def resend_email_verification(
        data: ResendEmailVerificationRequest,
    ) -> None:
        user = await UserRepository.get_by_email(data.email)

        if user is None:
            raise ValueError("Invalid email or password")

        if not user.password_hash:
            raise ValueError("This account does not use password authentication")

        if not verify_password(
            data.password,
            user.password_hash,
        ):
            raise ValueError("Invalid email or password")

        if user.is_verified:
            raise ValueError("This email is already verified")

        otp_hash = await EmailOTPService.send_otp(
            str(user.email),
            purpose="registration",
        )

        user.otp_hash = otp_hash
        user.otp_expires_at = EmailOTPService.get_expiry()
        user.otp_purpose = "registration"

        await user.save()

    # ============================================================
    # LOGIN
    # ============================================================

    @staticmethod
    async def begin_login(
        data: LoginRequest,
    ) -> dict:
        user = await UserRepository.get_by_email(data.email)

        if user is None:
            raise ValueError("Invalid email or password")

        if not user.is_verified:
            raise ValueError("Verify your email before logging in")

        if not user.password_hash:
            raise ValueError("This account uses Google sign-in")

        if not verify_password(
            data.password,
            user.password_hash,
        ):
            raise ValueError("Invalid email or password")

        return {
            "login_ticket": create_login_challenge_token(str(user.id)),
            "email": str(user.email),
        }

    # ============================================================
    # LOGIN OTP
    # ============================================================

    @staticmethod
    async def send_login_otp(
        login_ticket: str,
    ) -> None:
        payload = decode_token(login_ticket)

        if payload.get("type") != "login_challenge":
            raise ValueError("Invalid login challenge")

        user = await UserRepository.get_by_id(payload["sub"])

        if user is None:
            raise ValueError("Account not found")

        otp_hash = await EmailOTPService.send_otp(
            str(user.email),
            purpose="login",
        )

        user.otp_hash = otp_hash
        user.otp_expires_at = EmailOTPService.get_expiry()
        user.otp_purpose = "login"

        await user.save()

    @staticmethod
    async def complete_login(
        login_ticket: str,
        code: str,
    ) -> dict:
        payload = decode_token(login_ticket)

        if payload.get("type") != "login_challenge":
            raise ValueError("Invalid login challenge")

        user = await UserRepository.get_by_id(payload["sub"])

        if user is None:
            raise ValueError("Account not found")

        if not user.otp_hash or not user.otp_expires_at:
            raise ValueError("No verification code is available")

        if user.otp_purpose != "login":
            raise ValueError("Invalid verification code")

        valid = EmailOTPService.verify_otp(
            code,
            user.otp_hash,
            user.otp_expires_at,
        )

        if not valid:
            raise ValueError("Invalid or expired verification code")

        user.otp_hash = None
        user.otp_expires_at = None
        user.otp_purpose = None
        user.last_login = datetime.now(UTC)
        user.updated_at = datetime.now(UTC)

        await user.save()

        return {
            "access_token": create_access_token(str(user.id)),
            "refresh_token": create_refresh_token(str(user.id)),
        }

    # ============================================================
    # GOOGLE OTP
    # ============================================================

    @staticmethod
    async def send_google_otp(
        google_ticket: str,
    ) -> None:
        payload = decode_token(google_ticket)

        if payload.get("type") != "google_challenge":
            raise ValueError("Invalid Google sign-in challenge")

        user = await UserRepository.get_by_id(payload["sub"])

        if user is None:
            raise ValueError("Account not found")

        otp_hash = await EmailOTPService.send_otp(
            str(user.email),
            purpose="google_login",
        )

        user.otp_hash = otp_hash
        user.otp_expires_at = EmailOTPService.get_expiry()
        user.otp_purpose = "google_login"

        await user.save()

    @staticmethod
    async def complete_google_login(
        google_ticket: str,
        code: str,
    ) -> dict:
        payload = decode_token(google_ticket)

        if payload.get("type") != "google_challenge":
            raise ValueError("Invalid Google sign-in challenge")

        user = await UserRepository.get_by_id(payload["sub"])

        if user is None:
            raise ValueError("Account not found")

        if not user.otp_hash or not user.otp_expires_at:
            raise ValueError("No verification code is available")

        if user.otp_purpose != "google_login":
            raise ValueError("Invalid verification code")

        valid = EmailOTPService.verify_otp(
            code,
            user.otp_hash,
            user.otp_expires_at,
        )

        if not valid:
            raise ValueError("Invalid or expired verification code")

        user.is_verified = True
        user.otp_hash = None
        user.otp_expires_at = None
        user.otp_purpose = None
        user.last_login = datetime.now(UTC)
        user.updated_at = datetime.now(UTC)

        await user.save()

        return {
            "access_token": create_access_token(str(user.id)),
            "refresh_token": create_refresh_token(str(user.id)),
        }

    # ============================================================
    # PASSWORD CHANGE
    # ============================================================

    @staticmethod
    async def send_password_change_otp(
        user: User,
    ) -> None:
        otp_hash = await EmailOTPService.send_otp(
            str(user.email),
            purpose="password_change",
        )

        user.otp_hash = otp_hash
        user.otp_expires_at = EmailOTPService.get_expiry()
        user.otp_purpose = "password_change"

        await user.save()

    @staticmethod
    async def change_password(
        user: User,
        code: str,
        new_password: str,
    ) -> None:
        if not user.otp_hash or not user.otp_expires_at:
            raise ValueError("No verification code is available")

        if user.otp_purpose != "password_change":
            raise ValueError("Invalid verification code")

        valid = EmailOTPService.verify_otp(
            code,
            user.otp_hash,
            user.otp_expires_at,
        )

        if not valid:
            raise ValueError("Invalid or expired verification code")

        user.password_hash = hash_password(new_password)
        user.otp_hash = None
        user.otp_expires_at = None
        user.otp_purpose = None
        user.updated_at = datetime.now(UTC)

        await user.save()

    @staticmethod
    async def send_phone_change_otp(user: User) -> None:
        otp_hash = await EmailOTPService.send_otp(
            str(user.email),
            purpose="phone_change",
        )
        user.otp_hash = otp_hash
        user.otp_expires_at = EmailOTPService.get_expiry()
        user.otp_purpose = "phone_change"
        user.updated_at = datetime.now(UTC)
        await user.save()

    @staticmethod
    async def change_phone(
        user: User,
        phone_number: str,
        code: str,
    ) -> None:
        if not user.otp_hash or not user.otp_expires_at:
            raise ValueError("No verification code is available")
        if user.otp_purpose != "phone_change":
            raise ValueError("Invalid verification code")
        if not EmailOTPService.verify_otp(
            code,
            user.otp_hash,
            user.otp_expires_at,
        ):
            raise ValueError("Invalid or expired verification code")

        existing_phone = await UserRepository.get_by_phone(phone_number)
        if existing_phone and existing_phone.id != user.id:
            raise ValueError("Phone number already registered")

        user.phone_number = phone_number
        user.otp_hash = None
        user.otp_expires_at = None
        user.otp_purpose = None
        user.updated_at = datetime.now(UTC)
        await user.save()
