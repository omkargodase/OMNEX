import hashlib
import secrets
from datetime import datetime, timedelta, timezone

from argon2 import PasswordHasher
from cryptography.fernet import Fernet
from jose import jwt

from app.config import settings

password_hasher = PasswordHasher()


def hash_password(password: str) -> str:
    return password_hasher.hash(password)


def verify_password(password: str, password_hash: str) -> bool:
    try:
        password_hasher.verify(password_hash, password)
        return True
    except Exception:
        return False


def hash_token(token: str) -> str:
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def create_access_token(user_id: str, session_id: str) -> str:
    expires = datetime.now(timezone.utc) + timedelta(minutes=settings.access_token_minutes)
    payload = {"sub": user_id, "sid": session_id, "exp": expires, "scope": "access"}
    return jwt.encode(payload, settings.session_secret, algorithm="HS256")


def decode_access_token(token: str, *, verify_expiration: bool = True) -> dict:
    return jwt.decode(
        token,
        settings.session_secret,
        algorithms=["HS256"],
        options={"verify_exp": verify_expiration},
    )


def new_refresh_token() -> str:
    return secrets.token_urlsafe(48)


def _mfa_fernet() -> Fernet:
    key = hashlib.sha256(f"omnex:mfa:v1:{settings.mfa_encryption_secret}".encode("utf-8")).digest()
    import base64

    return Fernet(base64.urlsafe_b64encode(key))


def encrypt_mfa_secret(secret: str) -> str:
    return _mfa_fernet().encrypt(secret.encode("utf-8")).decode("ascii")


def decrypt_mfa_secret(ciphertext: str) -> str:
    return _mfa_fernet().decrypt(ciphertext.encode("ascii")).decode("utf-8")


def create_csrf_token() -> str:
    return secrets.token_urlsafe(32)
