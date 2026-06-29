"""Security utilities: password hashing and JWT token management."""

import uuid
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, Optional

from fastapi import HTTPException, status
from jose import JWTError, jwt
from passlib.context import CryptContext

from app.config import settings

# ---------------------------------------------------------------------------
# Password hashing
# ---------------------------------------------------------------------------

_pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_password(password: str) -> str:
    """Return the bcrypt hash of *password*."""
    return _pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Return True if *plain_password* matches *hashed_password*."""
    return _pwd_context.verify(plain_password, hashed_password)


# ---------------------------------------------------------------------------
# Token data carrier
# ---------------------------------------------------------------------------

@dataclass
class TokenData:
    """Payload extracted from a verified JWT."""

    user_id: uuid.UUID
    role: str
    building_id: Optional[uuid.UUID] = None
    email: Optional[str] = None


# ---------------------------------------------------------------------------
# Token creation
# ---------------------------------------------------------------------------

def _build_payload(data: Dict[str, Any], expires_delta: timedelta) -> Dict[str, Any]:
    payload = data.copy()
    expire = datetime.now(timezone.utc) + expires_delta
    payload["exp"] = expire
    payload["iat"] = datetime.now(timezone.utc)
    return payload


def create_access_token(
    data: Dict[str, Any],
    expires_delta: Optional[timedelta] = None,
) -> str:
    """Create a signed JWT access token.

    Args:
        data: Claims to embed (must include ``sub`` with the user ID string).
        expires_delta: Override default expiry from settings.

    Returns:
        Encoded JWT string.
    """
    if expires_delta is None:
        expires_delta = timedelta(minutes=settings.access_token_expire_minutes)
    payload = _build_payload(data, expires_delta)
    payload["token_type"] = "access"
    return jwt.encode(payload, settings.secret_key, algorithm=settings.algorithm)


def create_refresh_token(
    data: Dict[str, Any],
    expires_delta: Optional[timedelta] = None,
) -> str:
    """Create a signed JWT refresh token with a longer lifetime.

    Args:
        data: Claims to embed.
        expires_delta: Override default expiry from settings.

    Returns:
        Encoded JWT string.
    """
    if expires_delta is None:
        expires_delta = timedelta(days=settings.refresh_token_expire_days)
    payload = _build_payload(data, expires_delta)
    payload["token_type"] = "refresh"
    return jwt.encode(payload, settings.secret_key, algorithm=settings.algorithm)


# ---------------------------------------------------------------------------
# Token decoding / verification
# ---------------------------------------------------------------------------

def decode_token(token: str) -> Dict[str, Any]:
    """Decode and verify *token*.

    Args:
        token: Raw JWT string.

    Returns:
        Decoded payload dict.

    Raises:
        HTTPException 401 when the token is invalid or expired.
    """
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(
            token,
            settings.secret_key,
            algorithms=[settings.algorithm],
        )
        return payload
    except JWTError:
        raise credentials_exception


def extract_token_data(token: str) -> TokenData:
    """Decode *token* and return a :class:`TokenData` instance.

    Raises:
        HTTPException 401 on invalid token or missing required claims.
    """
    payload = decode_token(token)
    sub: Optional[str] = payload.get("sub")
    role: Optional[str] = payload.get("role")
    if sub is None or role is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token payload is missing required fields",
            headers={"WWW-Authenticate": "Bearer"},
        )
    try:
        user_id = uuid.UUID(sub)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid user ID in token",
            headers={"WWW-Authenticate": "Bearer"},
        )
    building_id_str: Optional[str] = payload.get("building_id")
    building_id = uuid.UUID(building_id_str) if building_id_str else None

    return TokenData(
        user_id=user_id,
        role=role,
        building_id=building_id,
        email=payload.get("email"),
    )
