"""Password hashing, HS256 JWT management, and auth/role dependencies."""
import os
from datetime import datetime, timedelta, timezone

import bcrypt
import jwt
from dotenv import load_dotenv
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from db import get_db
from models import User

load_dotenv()

ALGORITHM = "HS256"
bearer_scheme = HTTPBearer(auto_error=False)


def _get_jwt_secret() -> str:
    """Read JWT signing secret from environment; fail fast if missing."""
    secret = os.getenv("JWT_SECRET", "")
    if not secret:
        raise RuntimeError("JWT_SECRET is not configured")
    return secret


def _get_jwt_expire_minutes() -> int:
    """Read JWT expiration duration in minutes from environment."""
    raw = os.getenv("JWT_EXPIRE_MINUTES", "60")
    return int(raw)


def hash_password(password: str) -> str:
    """Hash a password with bcrypt after enforcing the 72-byte limit."""
    pw_bytes = password.encode("utf-8")
    if len(pw_bytes) > 72:
        raise ValueError("Password exceeds bcrypt 72-byte limit")
    return bcrypt.hashpw(pw_bytes, bcrypt.gensalt()).decode("utf-8")


def verify_password(password: str, password_hash: str) -> bool:
    """Verify a password against a bcrypt hash without raising on >72 bytes."""
    pw_bytes = password.encode("utf-8")
    if len(pw_bytes) > 72:
        return False
    return bcrypt.checkpw(pw_bytes, password_hash.encode("utf-8"))


def create_access_token(user_id: int, role: str) -> str:
    """Create an HS256 JWT using real UTC time for expiry."""
    now_utc = datetime.now(timezone.utc)
    expire_at = now_utc + timedelta(minutes=_get_jwt_expire_minutes())
    payload = {
        "sub": str(user_id),
        "role": role,
        "exp": expire_at,
    }
    return jwt.encode(payload, _get_jwt_secret(), algorithm=ALGORITHM)


def decode_access_token(token: str) -> dict:
    """Validate HS256 JWT signature, expiry, and required claims."""
    credentials_error = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid or expired token",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(
            token,
            _get_jwt_secret(),
            algorithms=[ALGORITHM],
            options={"require": ["sub", "role", "exp"]},
        )
        user_id = int(payload["sub"])
        role = payload["role"]
        if not isinstance(role, str) or not role:
            raise credentials_error
    except (jwt.PyJWTError, ValueError, TypeError):
        raise credentials_error
    return {"user_id": user_id, "role": role}


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    db: Session = Depends(get_db),
) -> User:
    """Resolve and return the authenticated User from the Bearer JWT."""
    if credentials is None or credentials.scheme.lower() != "bearer" or not credentials.credentials:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated",
            headers={"WWW-Authenticate": "Bearer"},
        )
    claims = decode_access_token(credentials.credentials)
    user = db.get(User, claims["user_id"])
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return user


def require_roles(*allowed_roles: str):
    """Build a dependency that enforces server-side role authorization."""
    def _check_role(current_user: User = Depends(get_current_user)) -> User:
        if current_user.role not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Insufficient permissions",
            )
        return current_user

    return _check_role
