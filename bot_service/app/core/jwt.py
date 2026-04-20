from jose import ExpiredSignatureError, JWTError, jwt

from app.core.config import get_settings


def decode_and_validate(token: str) -> dict:
    settings = get_settings()
    try:
        payload = jwt.decode(token, settings.jwt_secret, algorithms=[settings.jwt_alg])
    except ExpiredSignatureError as exc:
        raise ValueError("Token expired.") from exc
    except JWTError as exc:
        raise ValueError("Invalid token.") from exc

    if not payload.get("sub"):
        raise ValueError("Token subject is missing.")
    return payload
