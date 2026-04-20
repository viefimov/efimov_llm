from app.core.security import create_access_token, decode_token, hash_password, verify_password


def test_hash_and_verify_password() -> None:
    password = "very_secret_password"
    password_hash = hash_password(password)

    assert password_hash != password
    assert verify_password(password, password_hash) is True
    assert verify_password("wrong_password", password_hash) is False


def test_create_and_decode_access_token() -> None:
    token = create_access_token(sub="42", role="user", expires_minutes=10)
    payload = decode_token(token)

    assert payload["sub"] == "42"
    assert payload["role"] == "user"
    assert "iat" in payload
    assert "exp" in payload
