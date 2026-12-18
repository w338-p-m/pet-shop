from fastapi import APIRouter, Depends, Query
from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from database import get_db
from dependencies import require_admin
from models import User as UserModel
from schemas.admin_user import AdminUserOut
from schemas.common import ApiResponse, ListData


router = APIRouter(prefix="/api/admin/users", tags=["后台-用户"])


@router.get("", response_model=ApiResponse[ListData[AdminUserOut]])
def list_admin_users(
    page: int = Query(default=1, ge=1),
    size: int = Query(default=10, ge=1, le=100),
    keyword: str | None = Query(default=None, max_length=50),
    role: str | None = Query(default=None, max_length=20),
    db: Session = Depends(get_db),
    current_admin=Depends(require_admin),
):
    """Return the read-only user list without password hashes."""

    conditions = []
    if keyword:
        pattern = f"%{keyword.strip()}%"
        conditions.append(
            or_(
                UserModel.username.ilike(pattern),
                UserModel.nickname.ilike(pattern),
            )
        )
    if role:
        conditions.append(UserModel.role == role)

    total = db.scalar(
        select(func.count(UserModel.id)).where(*conditions),
    ) or 0
    users = db.scalars(
        select(UserModel)
        .where(*conditions)
        .order_by(UserModel.id)
        .offset((page - 1) * size)
        .limit(size),
    ).all()

    return {
        "code": 0,
        "message": "success",
        "data": {
            "items": [
                {
                    "id": user.id,
                    "username": user.username,
                    "nickname": user.nickname,
                    "phone": user.phone,
                    "role": user.role,
                    "avatar": user.avatar,
                    "created_at": user.created_at,
                }
                for user in users
            ],
            "total": total,
            "page": page,
            "size": size,
        },
    }
