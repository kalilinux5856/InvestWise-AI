from datetime import UTC, datetime, timedelta
from typing import Any

import jwt

from app.core.config import settings


def _create_token(
    subject: str,
    token_type: str,
    expires_delta: timedelta,
) -> str:
    """
    Create a JWT token.
    """

    now = datetime.now(UTC)

    payload: dict[str, Any] = {
        "sub": subject,
        "type": token_type,
        "iat": now,
        "exp": now + expires_delta,
    }

    return jwt.encode(
        payload,
        settings.jwt_secret_key,
        algorithm=settings.jwt_algorithm,
    )


def create_access_token(user_id: str) -> str:
    return _create_token(
        subject=user_id,
        token_type="access",
        expires_delta=timedelta(
            minutes=settings.access_token_expire_minutes
        ),
    )


def create_refresh_token(user_id: str) -> str:
    return _create_token(
        subject=user_id,
        token_type="refresh",
        expires_delta=timedelta(
            days=settings.refresh_token_expire_days
        ),
    )


def create_login_challenge_token(user_id: str) -> str:
    return _create_token(
        subject=user_id,
        token_type="login_challenge",
        expires_delta=timedelta(minutes=10),
    )


def create_google_challenge_token(user_id: str) -> str:
    return _create_token(
        subject=user_id,
        token_type="google_challenge",
        expires_delta=timedelta(minutes=10),
    )


def decode_token(token: str) -> dict[str, Any]:
    return jwt.decode(
        token,
        settings.jwt_secret_key,
        algorithms=[settings.jwt_algorithm],
    )
