from pydantic import BaseModel, EmailStr, Field


class RegistrationRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=12, max_length=128)


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=12, max_length=128)


class MfaVerifyRequest(BaseModel):
    code: str = Field(min_length=6, max_length=6)


class LoginResponse(BaseModel):
    csrf_token: str
    access_expires_in: int
    mfa_enabled: bool


class RegistrationResponse(BaseModel):
    user_id: str
    email: EmailStr
    status: str


class CurrentUserResponse(BaseModel):
    user_id: str
    email: EmailStr
    roles: list[str]
    permissions: list[str]
    mfa_enabled: bool


class MfaEnrollmentResponse(BaseModel):
    secret: str
    otpauth_url: str
