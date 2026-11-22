import pytest

from app.config import Settings
from app.shared.security.security import create_csrf_token, hash_password, verify_password


def test_password_hash_and_verification():
    password_hash = hash_password("a-strong-development-password")
    assert password_hash != "a-strong-development-password"
    assert verify_password("a-strong-development-password", password_hash)
    assert not verify_password("wrong-password", password_hash)


def test_csrf_token_is_random():
    first = create_csrf_token()
    second = create_csrf_token()
    assert first
    assert second
    assert first != second


def test_production_requires_explicit_distinct_secrets_and_secure_cookies():
    with pytest.raises(ValueError):
        Settings(environment="production")

    production = Settings(
        environment="production",
        session_secret="session-secret-value-that-is-long-enough-123456",
        mfa_encryption_secret="mfa-encryption-secret-that-is-long-enough-123456",
    )
    assert production.secure_cookies is True
