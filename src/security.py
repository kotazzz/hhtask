from datetime import datetime, timedelta, timezone
from typing import Any, Dict, Optional, Union

import bcrypt
import jwt

from src.config import settings


Subject = Union[str, int]


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


def get_password_hash(password: str) -> str:
    if not isinstance(password, str) or password == "":
        raise ValueError("password must be a non-empty string")
    salt = bcrypt.gensalt()
    return bcrypt.hashpw(password.encode("utf-8"), salt).decode("utf-8")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    if not hashed_password:
        return False
    try:
        return bcrypt.checkpw(plain_password.encode("utf-8"), hashed_password.encode("utf-8"))
    except Exception:
        return False


def _encode_jwt(payload: Dict[str, Any]) -> str:
    return jwt.encode(payload, settings.JWT_SECRET_KEY, algorithm=settings.JWT_ALGORITHM)


def decode_token(token: str, *, verify_exp: bool = True) -> Dict[str, Any]:
    return jwt.decode(
        token,
        settings.JWT_SECRET_KEY,
        algorithms=[settings.JWT_ALGORITHM],
        options={"verify_exp": verify_exp},
    )


def create_access_token(
    subject: Subject,
    *,
    token_version: int,
    expires_delta: Optional[timedelta] = None,
    extra_claims: Optional[Dict[str, Any]] = None,
) -> str:
    expire = _utcnow() + (expires_delta if expires_delta is not None else timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES))
    payload: Dict[str, Any] = {
        "sub": str(subject),
        "type": "access",
        "tv": int(token_version),  # token version claim
        "iat": int(_utcnow().timestamp()),
        "exp": expire,
    }
    if extra_claims:
        payload.update(extra_claims)
    return _encode_jwt(payload)


def create_refresh_token(
    subject: Subject,
    *,
    token_version: int,
    expires_delta: Optional[timedelta] = None,
    extra_claims: Optional[Dict[str, Any]] = None,
) -> str:
    expire = _utcnow() + (expires_delta if expires_delta is not None else timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS))
    payload: Dict[str, Any] = {
        "sub": str(subject),
        "type": "refresh",
        "tv": int(token_version),  # token version claim
        "iat": int(_utcnow().timestamp()),
        "exp": expire,
    }
    if extra_claims:
        payload.update(extra_claims)
    return _encode_jwt(payload)


def create_token_pair(
    subject: Subject,
    *,
    token_version: int,
    extra_claims: Optional[Dict[str, Any]] = None,
) -> Dict[str, str]:
    return {
        "access_token": create_access_token(subject, token_version=token_version, extra_claims=extra_claims),
        "refresh_token": create_refresh_token(subject, token_version=token_version, extra_claims=extra_claims),
        "token_type": "bearer",
    }


def is_token_version_valid(decoded_token: Dict[str, Any], current_version: int) -> bool:
    try:
        return int(decoded_token.get("tv")) == int(current_version)
    except Exception:
        return False
