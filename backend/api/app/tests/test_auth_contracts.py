import asyncio
from unittest.mock import AsyncMock

import pytest
from fastapi import HTTPException
from fastapi.security import HTTPAuthorizationCredentials
from starlette.requests import Request

from app.core.jwt import create_access_token, create_login_challenge_token
from app.core.config import settings
from app.dependencies.auth import get_current_user
from app.models.user import User
from app.routers import auth
from app.schemas.auth import RegisterRequest


def test_registration_contract_preserves_phone_number() -> None:
    request = RegisterRequest.model_validate(
        {
            "full_name": "Test Investor",
            "email": "investor@example.com",
            "phone_number": "+919876543210",
            "password": "a-secure-password",
        }
    )

    assert request.phone_number == "+919876543210"


def test_non_access_tokens_cannot_authenticate(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(User, "get", AsyncMock())
    credentials = HTTPAuthorizationCredentials(
        scheme="Bearer",
        credentials=create_login_challenge_token("user-id"),
    )

    with pytest.raises(HTTPException, match="Invalid access token"):
        asyncio.run(get_current_user(credentials))


def test_access_token_loads_an_active_user(monkeypatch: pytest.MonkeyPatch) -> None:
    user = User.model_construct(
        full_name="Test Investor",
        email="investor@example.com",
        phone_number="+919876543210",
        password_hash="hash",
        is_verified=True,
    )
    monkeypatch.setattr(User, "get", AsyncMock(return_value=user))
    credentials = HTTPAuthorizationCredentials(
        scheme="Bearer",
        credentials=create_access_token("user-id"),
    )

    result = asyncio.run(get_current_user(credentials))

    assert result.email == "investor@example.com"


def test_google_login_uses_the_frontend_proxy_callback(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    class GoogleClient:
        async def authorize_redirect(self, request: Request, redirect_uri: str):
            return redirect_uri

    class OAuthClient:
        google = GoogleClient()

    monkeypatch.setattr(auth, "_google_oauth", lambda: OAuthClient())
    monkeypatch.setattr(
        settings,
        "google_redirect_uri",
        "http://127.0.0.1:5173/api/auth/google/callback",
    )
    request = Request({"type": "http", "method": "GET", "path": "/auth/google/login", "headers": []})

    result = asyncio.run(auth.google_login(request))

    assert result == "http://127.0.0.1:5173/api/auth/google/callback"
