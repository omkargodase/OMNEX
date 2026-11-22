import hmac
from dataclasses import dataclass
from datetime import datetime, timezone
from uuid import UUID

from fastapi import Depends, HTTPException, Request, status
from jose import JWTError
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.identity.models import (
    PermissionModel,
    RoleModel,
    RolePermissionModel,
    UserModel,
    UserRoleModel,
    UserSessionModel,
)
from app.shared.database.session import get_db_session, set_user_context
from app.shared.security.security import decode_access_token

ACCESS_COOKIE = "omnex_access"
REFRESH_COOKIE = "omnex_refresh"
CSRF_COOKIE = "omnex_csrf"


@dataclass
class AuthenticatedIdentity:
    user: UserModel
    session: UserSessionModel


async def get_authenticated_identity(
    request: Request,
    database: AsyncSession = Depends(get_db_session),
) -> AuthenticatedIdentity:
    token = request.cookies.get(ACCESS_COOKIE)
    if not token:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Authentication required")
    try:
        claims = decode_access_token(token)
        if claims.get("scope") != "access":
            raise ValueError("invalid token scope")
        user_id = UUID(claims["sub"])
        session_id = UUID(claims["sid"])
    except (JWTError, ValueError, KeyError, TypeError):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid or expired session") from None

    await set_user_context(database, str(user_id))
    session = await database.scalar(
        select(UserSessionModel).where(
            UserSessionModel.id == session_id,
            UserSessionModel.owner_user_id == user_id,
            UserSessionModel.revoked_at.is_(None),
            UserSessionModel.expires_at > datetime.now(timezone.utc),
        )
    )
    user = await database.get(UserModel, user_id)
    if session is None or user is None or user.status != "active":
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid or revoked session")
    return AuthenticatedIdentity(user=user, session=session)


async def require_csrf(request: Request) -> None:
    cookie_value = request.cookies.get(CSRF_COOKIE)
    header_value = request.headers.get("X-CSRF-Token")
    if not cookie_value or not header_value or not hmac.compare_digest(cookie_value, header_value):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="CSRF validation failed")


def require_permission(permission_name: str):
    async def check_permission(
        identity: AuthenticatedIdentity = Depends(get_authenticated_identity),
        database: AsyncSession = Depends(get_db_session),
    ) -> AuthenticatedIdentity:
        permission = await database.scalar(
            select(PermissionModel.id)
            .join(RolePermissionModel, RolePermissionModel.permission_id == PermissionModel.id)
            .join(RoleModel, RoleModel.id == RolePermissionModel.role_id)
            .join(UserRoleModel, UserRoleModel.role_id == RoleModel.id)
            .where(
                UserRoleModel.owner_user_id == identity.user.id,
                PermissionModel.name == permission_name,
            )
        )
        if permission is None:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Permission denied")
        return identity

    return check_permission


def require_recent_mfa(identity: AuthenticatedIdentity) -> None:
    verified_at = identity.session.mfa_verified_at
    if verified_at is None:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Recent MFA verification required")
    if verified_at.tzinfo is None:
        verified_at = verified_at.replace(tzinfo=timezone.utc)
    if (datetime.now(timezone.utc) - verified_at).total_seconds() > 600:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Recent MFA verification required")


async def get_role_and_permission_names(
    database: AsyncSession,
    user_id: UUID,
) -> tuple[list[str], list[str]]:
    role_result = await database.scalars(
        select(RoleModel.name)
        .join(UserRoleModel, UserRoleModel.role_id == RoleModel.id)
        .where(UserRoleModel.owner_user_id == user_id)
        .order_by(RoleModel.name)
    )
    permission_result = await database.scalars(
        select(PermissionModel.name)
        .join(RolePermissionModel, RolePermissionModel.permission_id == PermissionModel.id)
        .join(RoleModel, RoleModel.id == RolePermissionModel.role_id)
        .join(UserRoleModel, UserRoleModel.role_id == RoleModel.id)
        .where(UserRoleModel.owner_user_id == user_id)
        .distinct()
        .order_by(PermissionModel.name)
    )
    return list(role_result.all()), list(permission_result.all())
