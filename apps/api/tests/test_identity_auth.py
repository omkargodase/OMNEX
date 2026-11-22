import asyncio
import hashlib
import os
from uuid import uuid4

import asyncpg
import pyotp
import pytest
from sqlalchemy.engine import make_url


pytestmark = pytest.mark.skipif(
    os.getenv("OMNEX_RUN_PG_TESTS") != "1",
    reason="requires an explicitly configured PostgreSQL integration database",
)


def _register_and_login(client):
    client.cookies.clear()
    email = f"m1-{uuid4().hex}@example.org"
    password = "correct-horse-battery-staple-42"
    registered = client.post("/api/v1/auth/register", json={"email": email, "password": password})
    assert registered.status_code == 201, registered.text
    logged_in = client.post("/api/v1/auth/login", json={"email": email, "password": password})
    assert logged_in.status_code == 200, logged_in.text
    return email, password, logged_in.json()["csrf_token"], logged_in, registered


def test_registration_login_permissions_csrf_and_revocation(postgres_client):
    email, _, csrf, login_response, registration_response = _register_and_login(postgres_client)
    cookie_headers = login_response.headers.get_list("set-cookie")
    assert any("omnex_access=" in header and "httponly" in header.lower() for header in cookie_headers)
    assert any("omnex_refresh=" in header and "httponly" in header.lower() for header in cookie_headers)
    assert all("samesite=lax" in header.lower() for header in cookie_headers)
    assert "access_token" not in login_response.json()
    profile = postgres_client.get("/api/v1/auth/me")
    assert profile.status_code == 200
    assert profile.json()["email"] == email
    assert "user" in profile.json()["roles"]
    assert "market:read" in profile.json()["permissions"]
    assert "access_token" not in profile.json()

    database_url = make_url(os.environ["DATABASE_URL"])

    async def registered_audit_event():
        connection = await asyncpg.connect(
            host=database_url.host, port=database_url.port,
            user=database_url.username, password=database_url.password,
            database=database_url.database,
        )
        try:
            async with connection.transaction():
                await connection.execute(
                    "SELECT set_config('app.current_user_id', $1, true)", profile.json()["user_id"]
                )
                return await connection.fetchrow(
                    "SELECT actor_id, event_type, trace_id FROM audit_events "
                    "WHERE owner_user_id=$1 AND event_type='identity.user_registered'",
                    profile.json()["user_id"],
                )
        finally:
            await connection.close()

    audit_event = asyncio.run(registered_audit_event())
    assert str(audit_event["actor_id"]) == profile.json()["user_id"]
    assert audit_event["event_type"] == "identity.user_registered"
    assert audit_event["trace_id"] == registration_response.headers["x-trace-id"]

    admin_result = postgres_client.get("/api/v1/auth/admin/access-check")
    assert admin_result.status_code == 403

    csrf_rejected = postgres_client.post("/api/v1/auth/logout")
    assert csrf_rejected.status_code == 403
    logout = postgres_client.post("/api/v1/auth/logout", headers={"X-CSRF-Token": csrf})
    assert logout.status_code == 204
    assert postgres_client.get("/api/v1/auth/me").status_code == 401


def test_refresh_session_is_hashed_opaque_rotated_and_replay_rejected(postgres_client):
    _, _, csrf, _, _ = _register_and_login(postgres_client)
    old_access = postgres_client.cookies.get("omnex_access")
    old_refresh = postgres_client.cookies.get("omnex_refresh")
    assert old_access and old_refresh
    user_id = postgres_client.get("/api/v1/auth/me").json()["user_id"]
    database_url = make_url(os.environ["DATABASE_URL"])

    async def stored_refresh_hash():
        connection = await asyncpg.connect(
            host=database_url.host, port=database_url.port,
            user=database_url.username, password=database_url.password,
            database=database_url.database,
        )
        try:
            async with connection.transaction():
                await connection.execute("SELECT set_config('app.current_user_id', $1, true)", user_id)
                return await connection.fetchval(
                    "SELECT session_fingerprint_hash FROM user_sessions "
                    "WHERE owner_user_id=$1 AND revoked_at IS NULL ORDER BY created_at DESC LIMIT 1",
                    user_id,
                )
        finally:
            await connection.close()

    assert asyncio.run(stored_refresh_hash()) == hashlib.sha256(old_refresh.encode()).hexdigest()

    assert postgres_client.post("/api/v1/auth/refresh").status_code == 403
    refreshed = postgres_client.post(
        "/api/v1/auth/refresh", headers={"X-CSRF-Token": csrf}
    )
    assert refreshed.status_code == 200, refreshed.text
    assert postgres_client.cookies.get("omnex_refresh") != old_refresh

    postgres_client.cookies.set("omnex_access", old_access, path="/api/v1")
    postgres_client.cookies.set("omnex_refresh", old_refresh, path="/api/v1/auth")
    postgres_client.cookies.set("omnex_csrf", csrf, path="/api/v1")
    replay = postgres_client.post("/api/v1/auth/refresh", headers={"X-CSRF-Token": csrf})
    assert replay.status_code == 401


def test_mfa_enrollment_verification_rotates_session_and_gates_sensitive_action(postgres_client):
    _, _, csrf, _, _ = _register_and_login(postgres_client)
    initial_session = postgres_client.cookies.get("omnex_access")
    enrollment = postgres_client.post(
        "/api/v1/auth/mfa/enroll", headers={"X-CSRF-Token": csrf}
    )
    assert enrollment.status_code == 200, enrollment.text
    secret = enrollment.json()["secret"]
    assert secret and enrollment.json()["otpauth_url"].startswith("otpauth://totp/")

    profile = postgres_client.get("/api/v1/auth/me").json()
    database_url = make_url(os.environ["DATABASE_URL"])

    async def stored_mfa_secret():
        connection = await asyncpg.connect(
            host=database_url.host, port=database_url.port,
            user=database_url.username, password=database_url.password,
            database=database_url.database,
        )
        try:
            async with connection.transaction():
                await connection.execute("SELECT set_config('app.current_user_id', $1, true)", profile["user_id"])
                return await connection.fetchrow(
                    "SELECT credential_hash, secret_encrypted FROM mfa_credentials "
                    "WHERE owner_user_id=$1 ORDER BY created_at DESC LIMIT 1",
                    profile["user_id"],
                )
        finally:
            await connection.close()

    stored_credential = asyncio.run(stored_mfa_secret())
    assert stored_credential["credential_hash"] == hashlib.sha256(secret.encode()).hexdigest()
    assert stored_credential["secret_encrypted"] != secret

    blocked = postgres_client.post(
        "/api/v1/auth/sessions/revoke-all", headers={"X-CSRF-Token": csrf}
    )
    assert blocked.status_code == 403

    verified = postgres_client.post(
        "/api/v1/auth/mfa/verify",
        json={"code": pyotp.TOTP(secret).now()},
        headers={"X-CSRF-Token": csrf},
    )
    assert verified.status_code == 200, verified.text
    assert verified.json()["mfa_enabled"] is True
    assert postgres_client.cookies.get("omnex_access") != initial_session

    sessions = postgres_client.get("/api/v1/auth/sessions")
    assert sessions.status_code == 200
    assert any(item["current"] for item in sessions.json())

    revoked = postgres_client.post(
        "/api/v1/auth/sessions/revoke-all",
        headers={"X-CSRF-Token": verified.json()["csrf_token"]},
    )
    assert revoked.status_code == 204
    assert postgres_client.get("/api/v1/auth/me").status_code == 401


def test_postgres_rls_denies_unscoped_and_cross_user_session_reads(postgres_client):
    _register_and_login(postgres_client)
    user_id = postgres_client.get("/api/v1/auth/me").json()["user_id"]
    database_url = make_url(os.environ["DATABASE_URL"])

    async def check_rls():
        connection = await asyncpg.connect(
            host=database_url.host,
            port=database_url.port,
            user=database_url.username,
            password=database_url.password,
            database=database_url.database,
        )
        try:
            unscoped_count = await connection.fetchval("SELECT count(*) FROM user_sessions")
            transaction = connection.transaction()
            await transaction.start()
            await connection.execute(
                "SELECT set_config('app.current_user_id', $1, true)", user_id
            )
            own_count = await connection.fetchval("SELECT count(*) FROM user_sessions")
            await connection.execute(
                "SELECT set_config('app.current_user_id', $1, true)", str(uuid4())
            )
            other_user_count = await connection.fetchval("SELECT count(*) FROM user_sessions")
            await transaction.rollback()
            return unscoped_count, own_count, other_user_count
        finally:
            await connection.close()

    assert asyncio.run(check_rls()) == (0, 1, 0)
