import uuid

from fastapi import APIRouter, HTTPException, status

from app.modules.identity.schemas import LoginRequest, LoginResponse, MfaVerifyRequest
from app.shared.security.security import create_access_token, create_csrf_token

router = APIRouter(prefix="/auth", tags=["identity"])

# Foundation MFA challenge store. Replace with PostgreSQL-backed sessions in the
# first hardening step; no authentication is currently accepted in test mode.
_active_challenges: dict[str, str] = {}


@router.post("/login", response_model=LoginResponse)
async def login(payload: LoginRequest) -> LoginResponse:
    raise HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        detail="Credential authentication requires the PostgreSQL identity store",
    )


@router.post("/mfa/verify")
async def verify_mfa(payload: MfaVerifyRequest) -> dict:
    if payload.challenge_id not in _active_challenges:
        raise HTTPException(status_code=400, detail="Unknown or expired MFA challenge")
    if not payload.code.isdigit():
        raise HTTPException(status_code=400, detail="MFA code must contain digits only")
    raise HTTPException(status_code=501, detail="MFA verification requires PostgreSQL-backed credentials")
