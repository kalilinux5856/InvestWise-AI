from urllib.parse import urlencode

from fastapi import APIRouter, Depends, HTTPException, Request, status
from fastapi.responses import RedirectResponse

from app.core.config import settings
from app.dependencies.auth import get_current_user
from app.models.user import User
from app.schemas.auth import (
    ChangePasswordRequest,
    ChangePhoneRequest,
    GoogleOtpSendRequest,
    GoogleOtpVerifyRequest,
    LoginChallengeResponse,
    LoginOtpSendRequest,
    LoginOtpVerifyRequest,
    LoginRequest,
    RegisterRequest,
    RegisterResponse,
    ResendEmailVerificationRequest,
    TokenResponse,
    UserResponse,
    VerifyEmailRequest,
)
from app.services.auth_service import AuthService

router = APIRouter(
    prefix="/auth",
    tags=["Authentication"],
)


def _google_oauth():
    if not settings.google_client_id or not settings.google_client_secret:
        raise RuntimeError("Google sign-in is not configured on the server")
    try:
        from authlib.integrations.starlette_client import OAuth
    except ImportError as error:
        raise RuntimeError(
            "Authlib is not installed. Install backend requirements first."
        ) from error

    oauth = OAuth()
    oauth.register(
        name="google",
        client_id=settings.google_client_id,
        client_secret=settings.google_client_secret,
        server_metadata_url="https://accounts.google.com/.well-known/openid-configuration",
        client_kwargs={"scope": "openid email profile"},
    )
    return oauth


@router.get("/google/login")
async def google_login(request: Request):
    try:
        return await _google_oauth().google.authorize_redirect(
            request,
            settings.google_redirect_uri,
        )
    except RuntimeError as error:
        return RedirectResponse(
            f"{settings.frontend_url}?{urlencode({'auth_error': 'Google sign-in is unavailable.'})}",
        )


@router.get("/google/callback")
async def google_callback(request: Request):
    try:
        oauth = _google_oauth()
        token = await oauth.google.authorize_access_token(request)
        user_info = token.get("userinfo") or await oauth.google.userinfo(
            token=token
        )
        ticket = await AuthService.begin_google_login(
            user_info["email"],
            user_info.get("name", ""),
            user_info["sub"],
        )
        return RedirectResponse(
            f"{settings.frontend_url}?{urlencode({'google_ticket': ticket})}",
        )
    except Exception:
        return RedirectResponse(
            f"{settings.frontend_url}?{urlencode({'auth_error': 'Google sign-in could not be completed.'})}",
        )


@router.post(
    "/register",
    response_model=RegisterResponse,
    status_code=status.HTTP_201_CREATED,
)
async def register(request: RegisterRequest):
    try:
        user = await AuthService.register_user(request)

        return RegisterResponse(
            message="User registered successfully.",
            email=user.email,
        )

    except (ValueError, RuntimeError) as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST
            if isinstance(e, ValueError)
            else status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(e),
        )


@router.post("/verify-email")
async def verify_email(request: VerifyEmailRequest):
    try:
        await AuthService.verify_email(
            request.email,
            request.code,
        )

        return {"message": "Email verified successfully."}

    except (ValueError, RuntimeError) as error:
        raise HTTPException(
            status_code=400 if isinstance(error, ValueError) else 503,
            detail=str(error),
        ) from error


@router.post("/resend-email-verification")
async def resend_email_verification(
    request: ResendEmailVerificationRequest,
):
    try:
        await AuthService.resend_email_verification(request)

        return {"message": "Verification code sent."}

    except (ValueError, RuntimeError) as error:
        raise HTTPException(
            status_code=400 if isinstance(error, ValueError) else 503,
            detail=str(error),
        ) from error


@router.post("/change-password/send-otp")
async def send_password_change_otp(
    current_user: User = Depends(get_current_user),
):
    try:
        await AuthService.send_password_change_otp(
            current_user,
        )

        return {"message": "Password change code sent to your email."}

    except (ValueError, RuntimeError) as error:
        raise HTTPException(
            status_code=400 if isinstance(error, ValueError) else 503,
            detail=str(error),
        ) from error


@router.post("/change-password")
async def change_password(
    request: ChangePasswordRequest,
    current_user: User = Depends(get_current_user),
):
    try:
        await AuthService.change_password(
            current_user,
            request.code,
            request.new_password,
        )

        return {"message": "Password updated successfully."}

    except (ValueError, RuntimeError) as error:
        raise HTTPException(
            status_code=400 if isinstance(error, ValueError) else 503,
            detail=str(error),
        ) from error


@router.post("/change-phone/send-otp")
async def send_phone_change_otp(
    current_user: User = Depends(get_current_user),
):
    try:
        await AuthService.send_phone_change_otp(current_user)
        return {"message": "Phone change code sent to your email."}
    except (ValueError, RuntimeError) as error:
        raise HTTPException(
            status_code=400 if isinstance(error, ValueError) else 503,
            detail=str(error),
        ) from error


@router.post("/change-phone")
async def change_phone(
    request: ChangePhoneRequest,
    current_user: User = Depends(get_current_user),
):
    try:
        await AuthService.change_phone(
            current_user,
            request.phone_number,
            request.code,
        )
        return {"message": "Phone number updated successfully."}
    except (ValueError, RuntimeError) as error:
        raise HTTPException(
            status_code=400 if isinstance(error, ValueError) else 503,
            detail=str(error),
        ) from error


@router.post(
    "/login",
    response_model=LoginChallengeResponse,
)
async def login(request: LoginRequest):
    try:
        challenge = await AuthService.begin_login(request)

        return LoginChallengeResponse(
            **challenge,
            message="A verification code will be sent to your email.",
        )

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(error),
        ) from error


@router.post("/login/send-otp")
async def send_login_otp(
    request: LoginOtpSendRequest,
):
    try:
        await AuthService.send_login_otp(
            request.login_ticket,
        )

        return {"message": "Verification code sent to your email."}

    except (ValueError, RuntimeError) as error:
        raise HTTPException(
            status_code=400 if isinstance(error, ValueError) else 503,
            detail=str(error),
        ) from error


@router.post(
    "/login/verify-otp",
    response_model=TokenResponse,
)
async def verify_login_otp(
    request: LoginOtpVerifyRequest,
):
    try:
        tokens = await AuthService.complete_login(
            request.login_ticket,
            request.code,
        )

        return TokenResponse(**tokens)

    except (ValueError, RuntimeError) as error:
        raise HTTPException(
            status_code=401 if isinstance(error, ValueError) else 503,
            detail=str(error),
        ) from error


@router.post("/google/send-otp")
async def send_google_otp(
    request: GoogleOtpSendRequest,
):
    try:
        await AuthService.send_google_otp(
            request.google_ticket,
        )

        return {
            "message": "Verification code sent to your Google account email."
        }

    except (ValueError, RuntimeError) as error:
        raise HTTPException(
            status_code=400 if isinstance(error, ValueError) else 503,
            detail=str(error),
        ) from error


@router.post(
    "/google/verify-otp",
    response_model=TokenResponse,
)
async def verify_google_otp(
    request: GoogleOtpVerifyRequest,
):
    try:
        tokens = await AuthService.complete_google_login(
            request.google_ticket,
            request.code,
        )

        return TokenResponse(**tokens)

    except (ValueError, RuntimeError) as error:
        raise HTTPException(
            status_code=401 if isinstance(error, ValueError) else 503,
            detail=str(error),
        ) from error


@router.get("/me", response_model=UserResponse)
async def get_profile(current_user: User = Depends(get_current_user)):
    return UserResponse(
        id=str(current_user.id),
        full_name=current_user.full_name,
        email=current_user.email,
        phone_number=current_user.phone_number,
        is_verified=current_user.is_verified,
    )
