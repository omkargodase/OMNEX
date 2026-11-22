import hashlib
import secrets
from datetime import datetime, timedelta, timezone
from uuid import UUID, uuid4

import pyotp
from fastapi import APIRouter, Depends, HTTPException, Request, Response, status
from jose import JWTError
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.modules.identity.dependencies import (
    ACCESS_COOKIE,
    CSRF_COOKIE,
    REFRESH_COOKIE,
    AuthenticatedIdentity,
    get_authenticated_identity,
    get_role_and_permission_names,
    require_csrf,
    require_permission,
    require_recent_mfa,
)
from app.modules.identity.models import (
    AuditEventModel,
    MfaCredentialModel,
    RoleModel,
    UserModel,
    UserRoleModel,
    UserSessionModel,
)
from app.modules.identity.schemas import (
    CurrentUserResponse,
    LoginRequest,
    LoginResponse,
    MfaEnrollmentResponse,
    MfaVerifyRequest,
    RegistrationRequest,
    RegistrationResponse,
)
from app.shared.database.session import get_db_session, set_user_context
from app.shared.security.security import (
    create_access_token,
    create_csrf_token,
    decrypt_mfa_secret,
    encrypt_mfa_secret,
    hash_password,
    hash_token,
    new_refresh_token,
    decode_access_token,
    verify_password,
)

router = APIRouter(prefix="/auth", tags=["identity"])


def _set_auth_cookies(response: Response, user_id: UUID, session_id: UUID, refresh_token: str) -> str:
    csrf_token = create_csrf_token()
    response.set_cookie(
        ACCESS_COOKIE,
        create_access_token(str(user_id), str(session_id)),
        max_age=settings.access_token_minutes * 60,
        httponly=True,
        secure=settings.secure_cookies,
        samesite="lax",
        path="/api/v1",
    )
    response.set_cookie(
        REFRESH_COOKIE,
        refresh_token,
        max_age=settings.refresh_token_days * 24 * 60 * 60,
        httponly=True,
        secure=settings.secure_cookies,
        samesite="lax",
        path="/api/v1/auth",
    )
    response.set_cookie(
        CSRF_COOKIE,
        csrf_token,
        max_age=settings.refresh_token_days * 24 * 60 * 60,
        httponly=False,
        secure=settings.secure_cookies,
        samesite="lax",
        path="/api/v1",
    )
    return csrf_token


def _clear_auth_cookies(response: Response) -> None:
    for name, path, http_only in (
        (ACCESS_COOKIE, "/api/v1", True),
        (REFRESH_COOKIE, "/api/v1/auth", True),
        (CSRF_COOKIE, "/api/v1", False),
    ):
        response.set_cookie(
            name, "", max_age=0, httponly=http_only,
            secure=settings.secure_cookies, samesite="lax", path=path,
        )


def _audit(request: Request, user_id: UUID, event_type: str, entity_id: UUID) -> AuditEventModel:
    digest = hashlib.sha256(f"{event_type}:{entity_id}".encode("utf-8")).hexdigest()
    return AuditEventModel(
        id=uuid4(), owner_user_id=user_id, actor_id=user_id,
        event_type=event_type, entity_type="identity", entity_id=entity_id,
        payload_hash=digest, trace_id=getattr(request.state, "trace_id", "unknown"),
    )


@router.post("/register", response_model=RegistrationResponse, status_code=status.HTTP_201_CREATED)
async def register(
    payload: RegistrationRequest,
    request: Request,
    database: AsyncSession = Depends(get_db_session),
) -> RegistrationResponse:
    user = UserModel(
        id=uuid4(), email=str(payload.email).lower(), password_hash=hash_password(payload.password),
        mfa_enabled=False, status="active",
    )
    database.add(user)
    try:
        await database.flush()
    except IntegrityError:
        await database.rollback()
        raise HTTPException(status_code=409, detail="An account with this email already exists") from None

    await set_user_context(database, str(user.id))
    role_id = await database.scalar(select(RoleModel.id).where(RoleModel.name == "user"))
    if role_id is None:
        raise HTTPException(status_code=503, detail="Identity roles are unavailable; apply database migrations")
    database.add(UserRoleModel(owner_user_id=user.id, role_id=role_id))
    database.add(_audit(request, user.id, "identity.user_registered", user.id))
    await database.commit()
    return RegistrationResponse(user_id=str(user.id), email=user.email, status=user.status)


@router.post("/login", response_model=LoginResponse)
async def login(
    payload: LoginRequest,
    request: Request,
    response: Response,
    database: AsyncSession = Depends(get_db_session),
) -> LoginResponse:
    user = await database.scalar(select(UserModel).where(UserModel.email == str(payload.email).lower()))
    if user is None or user.status != "active" or not verify_password(payload.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid email or password")

    now = datetime.now(timezone.utc)
    session_id = uuid4()
    refresh_token = new_refresh_token()
    await set_user_context(database, str(user.id))
    session = UserSessionModel(
        id=session_id, owner_user_id=user.id, session_fingerprint_hash=hash_token(refresh_token),
        expires_at=now + timedelta(days=settings.refresh_token_days),
    )
    database.add(session)
    database.add(_audit(request, user.id, "identity.login_succeeded", session_id))
    await database.commit()
    csrf_token = _set_auth_cookies(response, user.id, session_id, refresh_token)
    return LoginResponse(
        csrf_token=csrf_token,
        access_expires_in=settings.access_token_minutes * 60,
        mfa_enabled=user.mfa_enabled,
    )


@router.get("/me", response_model=CurrentUserResponse)
async def current_user(
    identity: AuthenticatedIdentity = Depends(require_permission("profile:read")),
    database: AsyncSession = Depends(get_db_session),
) -> CurrentUserResponse:
    roles, permissions = await get_role_and_permission_names(database, identity.user.id)
    return CurrentUserResponse(
        user_id=str(identity.user.id), email=identity.user.email,
        roles=roles, permissions=permissions, mfa_enabled=identity.user.mfa_enabled,
    )


@router.post("/refresh", response_model=LoginResponse)
async def refresh_session(
    request: Request,
    response: Response,
    _: None = Depends(require_csrf),
    database: AsyncSession = Depends(get_db_session),
) -> LoginResponse:
    refresh_token = request.cookies.get(REFRESH_COOKIE)
    access_token = request.cookies.get(ACCESS_COOKIE)
    if not refresh_token or not access_token:
        raise HTTPException(status_code=401, detail="Refresh session is unavailable")
    try:
        claims = decode_access_token(access_token, verify_expiration=False)
        if claims.get("scope") != "access":
            raise ValueError("invalid scope")
        user_id, old_session_id = UUID(claims["sub"]), UUID(claims["sid"])
    except (JWTError, ValueError, KeyError, TypeError):
        raise HTTPException(status_code=401, detail="Invalid refresh session") from None

    await set_user_context(database, str(user_id))
    old_session = await database.scalar(
        select(UserSessionModel).where(
            UserSessionModel.id == old_session_id,
            UserSessionModel.owner_user_id == user_id,
            UserSessionModel.revoked_at.is_(None),
            UserSessionModel.expires_at > datetime.now(timezone.utc),
        )
    )
    user = await database.get(UserModel, user_id)
    if (
        old_session is None or user is None or user.status != "active"
        or not secrets.compare_digest(old_session.session_fingerprint_hash, hash_token(refresh_token))
    ):
        raise HTTPException(status_code=401, detail="Refresh session is invalid or revoked")

    now = datetime.now(timezone.utc)
    old_session.revoked_at = now
    new_session_id = uuid4()
    new_refresh = new_refresh_token()
    database.add(UserSessionModel(
        id=new_session_id, owner_user_id=user_id,
        session_fingerprint_hash=hash_token(new_refresh),
        expires_at=now + timedelta(days=settings.refresh_token_days),
        mfa_verified_at=old_session.mfa_verified_at,
    ))
    database.add(_audit(request, user_id, "identity.session_rotated", new_session_id))
    await database.commit()
    csrf_token = _set_auth_cookies(response, user_id, new_session_id, new_refresh)
    return LoginResponse(
        csrf_token=csrf_token,
        access_expires_in=settings.access_token_minutes * 60,
        mfa_enabled=user.mfa_enabled,
    )


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
async def logout(
    request: Request,
    response: Response,
    identity: AuthenticatedIdentity = Depends(get_authenticated_identity),
    _: None = Depends(require_csrf),
    database: AsyncSession = Depends(get_db_session),
) -> Response:
    identity.session.revoked_at = datetime.now(timezone.utc)
    database.add(_audit(request, identity.user.id, "identity.logout", identity.session.id))
    await database.commit()
    _clear_auth_cookies(response)
    response.status_code = status.HTTP_204_NO_CONTENT
    return response


@router.post("/mfa/enroll", response_model=MfaEnrollmentResponse)
async def enroll_mfa(
    identity: AuthenticatedIdentity = Depends(get_authenticated_identity),
    _: None = Depends(require_csrf),
    database: AsyncSession = Depends(get_db_session),
) -> MfaEnrollmentResponse:
    enabled = await database.scalar(
        select(MfaCredentialModel.id).where(
            MfaCredentialModel.owner_user_id == identity.user.id,
            MfaCredentialModel.enabled.is_(True),
        )
    )
    if enabled:
        raise HTTPException(status_code=409, detail="MFA is already enabled")
    pending = await database.scalars(
        select(MfaCredentialModel).where(
            MfaCredentialModel.owner_user_id == identity.user.id,
            MfaCredentialModel.enabled.is_(False),
        )
    )
    for credential in pending.all():
        await database.delete(credential)

    secret = pyotp.random_base32()
    database.add(MfaCredentialModel(
        id=uuid4(), owner_user_id=identity.user.id, credential_type="totp",
        credential_hash=hash_token(secret), secret_encrypted=encrypt_mfa_secret(secret), enabled=False,
    ))
    await database.commit()
    return MfaEnrollmentResponse(
        secret=secret,
        otpauth_url=pyotp.TOTP(secret).provisioning_uri(name=identity.user.email, issuer_name="OMNEX"),
    )


@router.post("/mfa/verify", response_model=LoginResponse)
async def verify_mfa(
    payload: MfaVerifyRequest,
    request: Request,
    response: Response,
    identity: AuthenticatedIdentity = Depends(get_authenticated_identity),
    _: None = Depends(require_csrf),
    database: AsyncSession = Depends(get_db_session),
) -> LoginResponse:
    credential = await database.scalar(
        select(MfaCredentialModel).where(
            MfaCredentialModel.owner_user_id == identity.user.id,
            MfaCredentialModel.credential_type == "totp",
        ).order_by(MfaCredentialModel.created_at.desc()).limit(1)
    )
    if credential is None or credential.secret_encrypted is None:
        raise HTTPException(status_code=409, detail="Enroll MFA before verification")
    secret = decrypt_mfa_secret(credential.secret_encrypted)
    if not pyotp.TOTP(secret).verify(payload.code, valid_window=1):
        raise HTTPException(status_code=401, detail="Invalid MFA code")

    now = datetime.now(timezone.utc)
    credential.enabled = True
    identity.user.mfa_enabled = True
    identity.session.revoked_at = now
    new_session_id = uuid4()
    refresh_token = new_refresh_token()
    database.add(UserSessionModel(
        id=new_session_id, owner_user_id=identity.user.id,
        session_fingerprint_hash=hash_token(refresh_token),
        expires_at=now + timedelta(days=settings.refresh_token_days),
        mfa_verified_at=now,
    ))
    database.add(_audit(request, identity.user.id, "identity.mfa_enabled_and_verified", new_session_id))
    await database.commit()
    csrf_token = _set_auth_cookies(response, identity.user.id, new_session_id, refresh_token)
    return LoginResponse(
        csrf_token=csrf_token,
        access_expires_in=settings.access_token_minutes * 60,
        mfa_enabled=True,
    )


@router.get("/sessions")
async def list_sessions(
    identity: AuthenticatedIdentity = Depends(require_permission("account:manage")),
    database: AsyncSession = Depends(get_db_session),
) -> list[dict]:
    rows = await database.scalars(
        select(UserSessionModel)
        .where(UserSessionModel.owner_user_id == identity.user.id)
        .order_by(UserSessionModel.created_at.desc())
    )
    return [
        {
            "session_id": str(row.id), "created_at": row.created_at,
            "expires_at": row.expires_at, "revoked_at": row.revoked_at,
            "current": row.id == identity.session.id,
        }
        for row in rows.all()
    ]


@router.post("/sessions/revoke-all", status_code=status.HTTP_204_NO_CONTENT)
async def revoke_all_sessions(
    request: Request,
    response: Response,
    identity: AuthenticatedIdentity = Depends(require_permission("account:manage")),
    _: None = Depends(require_csrf),
    database: AsyncSession = Depends(get_db_session),
) -> Response:
    require_recent_mfa(identity)
    rows = await database.scalars(
        select(UserSessionModel).where(
            UserSessionModel.owner_user_id == identity.user.id,
            UserSessionModel.revoked_at.is_(None),
        )
    )
    now = datetime.now(timezone.utc)
    for row in rows.all():
        row.revoked_at = now
    database.add(_audit(request, identity.user.id, "identity.all_sessions_revoked", identity.session.id))
    await database.commit()
    _clear_auth_cookies(response)
    response.status_code = status.HTTP_204_NO_CONTENT
    return response


@router.get("/admin/access-check")
async def admin_access_check(
    _: AuthenticatedIdentity = Depends(require_permission("admin:manage")),
) -> dict[str, str]:
    return {"status": "authorized"}
