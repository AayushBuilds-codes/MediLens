"""Security utilities: password hashing (bcrypt) and JWT token management (PyJWT)."""

from __future__ import annotations

import uuid
from datetime import datetime, timedelta, timezone
from typing import Any

import bcrypt
import jwt

from app.core.config import get_settings


def hash_password(plain_password: str) -> str:
    """Hash a password using bcrypt with a random salt."""
    password_bytes = plain_password.encode("utf-8")
    salt = bcrypt.gensalt(rounds=12)
    return bcrypt.hashpw(password_bytes, salt).decode("utf-8")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a plaintext password against its bcrypt hash."""
    try:
        return bcrypt.checkpw(
            plain_password.encode("utf-8"),
            hashed_password.encode("utf-8"),
        )
    except (ValueError, TypeError):
        return False


def create_token(
    subject: str,
    token_type: str,
    token_version: int,
    expires_delta: timedelta,
) -> tuple[str, datetime]:
    """Create a signed JWT token (`access` or `refresh`)."""
    settings = get_settings()
    now = datetime.now(timezone.utc)
    expire = now + expires_delta
    payload: dict[str, Any] = {
        "sub": subject,
        "type": token_type,
        "ver": token_version,
        "jti": str(uuid.uuid4()),
        "iat": int(now.timestamp()),
        "exp": int(expire.timestamp()),
    }
    encoded = jwt.encode(payload, settings.jwt_secret, algorithm=settings.JWT_ALGORITHM)
    return encoded, expire


def create_access_token(user_id: str, token_version: int) -> tuple[str, datetime]:
    settings = get_settings()
    return create_token(
        subject=user_id,
        token_type="access",
        token_version=token_version,
        expires_delta=timedelta(minutes=settings.JWT_ACCESS_TOKEN_EXPIRE_MINUTES),
    )


def create_refresh_token(user_id: str, token_version: int) -> tuple[str, datetime]:
    settings = get_settings()
    return create_token(
        subject=user_id,
        token_type="refresh",
        token_version=token_version,
        expires_delta=timedelta(days=settings.JWT_REFRESH_TOKEN_EXPIRE_DAYS),
    )


def decode_token(token: str, expected_type: str) -> dict[str, Any]:
    """Decode and validate a JWT token's signature, expiry, and type."""
    settings = get_settings()
    payload = jwt.decode(
        token,
        settings.jwt_secret,
        algorithms=[settings.JWT_ALGORITHM],
    )
    if payload.get("type") != expected_type:
        raise jwt.InvalidTokenError(f"Expected {expected_type} token.")
    if not payload.get("sub"):
        raise jwt.InvalidTokenError("Missing token subject.")
    return payload
