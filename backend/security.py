import os
from datetime import datetime, timedelta, timezone

import bcrypt
from jose import JWTError, jwt


# Support the repository's JWT_SECRET name and keep JWT_SECRET_KEY as a
# backwards-compatible alias for the local development setup.
JWT_SECRET_KEY = (
    os.getenv("JWT_SECRET")
    or os.getenv("JWT_SECRET_KEY")
    or "dev-only-pet-store-secret-change-before-deploy"
)
JWT_ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = int(
    os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "1440"),
)


def hash_password(password: str) -> str:
    """Hash a password with bcrypt; bcrypt accepts at most 72 bytes."""

    password_bytes = password.encode("utf-8")
    if len(password_bytes) > 72:
        raise ValueError("密码过长，UTF-8 编码后不能超过 72 字节")
    return bcrypt.hashpw(password_bytes, bcrypt.gensalt()).decode("utf-8")


def verify_password(password: str, password_hash: str) -> bool:
    """Compare a plain password with the stored bcrypt hash."""

    try:
        return bcrypt.checkpw(
            password.encode("utf-8"),
            password_hash.encode("utf-8"),
        )
    except (TypeError, ValueError):
        return False


def create_access_token(user_id: int, role: str) -> str:
    """Create a signed JWT containing the user ID and role."""

    now = datetime.now(timezone.utc)
    payload = {
        "sub": str(user_id),
        "role": role,
        "iat": now,
        "exp": now + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES),
    }
    return jwt.encode(payload, JWT_SECRET_KEY, algorithm=JWT_ALGORITHM)


def decode_access_token(token: str) -> dict:
    """Decode a JWT and raise JWTError when it is invalid or expired."""

    return jwt.decode(
        token,
        JWT_SECRET_KEY,
        algorithms=[JWT_ALGORITHM],
    )
