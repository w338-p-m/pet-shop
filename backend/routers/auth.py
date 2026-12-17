from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from database import get_db
from dependencies import get_current_user
from models import User
from schemas.auth import (
    LoginData,
    LoginRequest,
    RegisterRequest,
    UserOut,
)
from schemas.common import ApiResponse
from security import (
    create_access_token,
    hash_password,
    verify_password,
)


router = APIRouter(prefix="/api/auth", tags=["认证"])


@router.post("/login", response_model=ApiResponse[LoginData])
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    """Verify the bcrypt password and return a signed JWT."""

    user = db.scalar(
        select(User).where(User.username == payload.username.strip()),
    )
    if user is None or not verify_password(
        payload.password,
        user.password_hash,
    ):
        raise HTTPException(status_code=401, detail="用户名或密码错误")

    return {
        "code": 0,
        "message": "success",
        "data": {
            "token": create_access_token(user.id, user.role),
            "user": user,
        },
    }


@router.post("/register", response_model=ApiResponse[LoginData])
def register(payload: RegisterRequest, db: Session = Depends(get_db)):
    """Create a user and immediately return a JWT for frontend login."""

    username = payload.username.strip()
    existing = db.scalar(select(User).where(User.username == username))
    if existing is not None:
        raise HTTPException(status_code=422, detail="用户名已存在")

    try:
        password_hash = hash_password(payload.password)
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error))

    user = User(
        username=username,
        password_hash=password_hash,
        nickname=(payload.nickname or username).strip() or username,
        phone=payload.phone,
        role="user",
    )
    db.add(user)
    try:
        db.commit()
    except IntegrityError as error:
        db.rollback()
        raise HTTPException(status_code=422, detail="用户名已存在") from error
    db.refresh(user)

    return {
        "code": 0,
        "message": "success",
        "data": {
            "token": create_access_token(user.id, user.role),
            "user": user,
        },
    }


@router.get("/me", response_model=ApiResponse[UserOut])
def get_me(current_user: User = Depends(get_current_user)):
    """Return the user attached to the current Bearer token."""

    return {
        "code": 0,
        "message": "success",
        "data": current_user,
    }
