from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jose import JWTError
from sqlalchemy.orm import Session

from database import get_db
from models import User
from security import decode_access_token


bearer_scheme = HTTPBearer(auto_error=False)


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    db: Session = Depends(get_db),
) -> User:
    """Validate a JWT and load the matching user from SQLite."""

    if credentials is None:
        raise HTTPException(status_code=401, detail="未登录")

    if credentials.scheme.lower() != "bearer":
        raise HTTPException(status_code=401, detail="登录凭证格式错误")

    try:
        payload = decode_access_token(credentials.credentials)
        user_id = int(payload.get("sub", ""))
    except (JWTError, TypeError, ValueError):
        raise HTTPException(status_code=401, detail="登录已失效，请重新登录")

    user = db.get(User, user_id)
    if user is None:
        raise HTTPException(status_code=401, detail="用户不存在")

    return user


def require_admin(current_user: User = Depends(get_current_user)) -> User:
    """Allow only administrators to continue."""

    if current_user.role != "admin":
        raise HTTPException(status_code=403, detail="无权限访问")
    return current_user
