"""JWT 与鉴权依赖（演示版）。

合并进 A 的项目时：删掉本文件里的 login 接口，改用 A 的 /api/auth/login，
只保留 require_admin 这个依赖（或直接用 A 的）。
"""
import os
from datetime import datetime, timedelta, timezone

from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jose import JWTError, jwt
from sqlalchemy import select
from sqlalchemy.orm import Session

from db import User, get_db

# 正式项目用环境变量注入，且必须和 A 的 SECRET 一致
SECRET = os.environ.get("JWT_SECRET", "dev-secret-do-not-use-in-prod")
ALGO = "HS256"
EXPIRE_MINUTES = 120

bearer = HTTPBearer(auto_error=False)


def create_token(user: User) -> str:
    payload = {
        "sub": str(user.id),
        "role": user.role,
        "exp": datetime.now(timezone.utc) + timedelta(minutes=EXPIRE_MINUTES),
    }
    return jwt.encode(payload, SECRET, algorithm=ALGO)


def get_current_user(cred: HTTPAuthorizationCredentials = Depends(bearer)) -> dict:
    """解析 Bearer token → {id, role}；失败一律 401。"""
    if cred is None or not cred.credentials:
        raise HTTPException(401, "未登录")
    try:
        payload = jwt.decode(cred.credentials, SECRET, algorithms=[ALGO])
    except JWTError:
        raise HTTPException(401, "token 无效或已过期")
    user_id = int(payload.get("sub", 0))
    if not user_id:
        raise HTTPException(401, "token 缺少用户信息")
    return {"id": user_id, "role": payload.get("role", "user")}


def require_admin(user: dict = Depends(get_current_user)) -> dict:
    """只有 role=admin 能过；普通用户 403（不是 401）。"""
    if user["role"] != "admin":
        raise HTTPException(403, "无权限：需要管理员账号")
    return user
