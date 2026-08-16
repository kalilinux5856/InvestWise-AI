from datetime import UTC, datetime
from enum import Enum

from beanie import Document
from pydantic import EmailStr, Field

class UserRole(str, Enum):
    USER = "user"
    ADMIN = "admin"

class User(Document):
    full_name: str = Field(
    ...,
    min_length=2,
    max_length=100,
    )

    email: EmailStr

    phone_number: str = ""

    password_hash: str = ""

    google_subject: str | None = None

    is_active: bool = True

    is_verified: bool = False

    otp_hash: str | None = None

    otp_expires_at: datetime | None = None

    otp_purpose: str | None = None

    role: UserRole = UserRole.USER

    created_at: datetime = Field(
        default_factory=lambda: datetime.now(UTC)
    )

    updated_at: datetime = Field(
        default_factory=lambda: datetime.now(UTC)
    )

    last_login: datetime | None = None

    class Settings:
        name = "users"
