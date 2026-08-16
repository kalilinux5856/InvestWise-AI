from pydantic import BaseModel, ConfigDict, EmailStr, Field


# ============================================================
# REGISTRATION
# ============================================================

class RegisterRequest(BaseModel):
    full_name: str = Field(..., min_length=2, max_length=100)
    email: EmailStr
    phone_number: str = Field(..., min_length=8, max_length=20)
    password: str = Field(..., min_length=8)


class RegisterResponse(BaseModel):
    message: str
    email: EmailStr


class VerifyEmailRequest(BaseModel):
    email: EmailStr
    code: str = Field(..., min_length=4, max_length=10)


class ResendEmailVerificationRequest(BaseModel):
    email: EmailStr
    password: str


# ============================================================
# LOGIN
# ============================================================

class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class LoginChallengeResponse(BaseModel):
    login_ticket: str
    email: EmailStr
    message: str


class LoginOtpSendRequest(BaseModel):
    login_ticket: str


class LoginOtpVerifyRequest(BaseModel):
    login_ticket: str
    code: str = Field(..., min_length=4, max_length=10)


# ============================================================
# GOOGLE LOGIN
# ============================================================

class GoogleOtpSendRequest(BaseModel):
    google_ticket: str


class GoogleOtpVerifyRequest(BaseModel):
    google_ticket: str
    code: str = Field(..., min_length=4, max_length=10)


# ============================================================
# PASSWORD
# ============================================================

class ChangePasswordRequest(BaseModel):
    code: str = Field(..., min_length=4, max_length=10)
    new_password: str = Field(..., min_length=8)


class ChangePhoneRequest(BaseModel):
    phone_number: str = Field(..., min_length=8, max_length=20)
    code: str = Field(..., min_length=4, max_length=10)


# ============================================================
# TOKENS
# ============================================================

class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


# ============================================================
# USER
# ============================================================

class UserResponse(BaseModel):
    id: str
    full_name: str
    email: EmailStr
    phone_number: str
    is_verified: bool

    model_config = ConfigDict(from_attributes=True)
