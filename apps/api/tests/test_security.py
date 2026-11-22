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
