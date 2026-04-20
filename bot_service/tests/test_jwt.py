import pytest
from jose import jwt

from app.core.config import get_settings
from app.core.jwt import decode_and_validate


def test_decode_and_validate_valid_token() -> None:
    settings = get_settings()
    token = jwt.encode({"sub": "7", "role": "user", "exp": 9999999999},
                       settings.jwt_secret, settings.jwt_alg)

    payload = decode_and_validate(token)

    assert payload["sub"] == "7"


def test_decode_and_validate_invalid_token() -> None:
    with pytest.raises(ValueError):
        decode_and_validate("not-a-jwt")
