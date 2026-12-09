"""后台接口演示应用（独立可运行）。

启动：
    & $env:USERPROFILE\\.venvs\\petshop\\Scripts\\Activate.ps1
    cd "16-后台接口-fastapi"
    uvicorn app:app --reload --port 8001

打开 http://127.0.0.1:8001/docs 可以看到 5 个接口。
账号：admin / secret123（管理员）、user1 / pass123（普通用户，用来测 403）
"""
import bcrypt
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy import select

from db import Base, Product, SessionLocal, User, engine
from routers import admin_products
from schemas import LoginIn, ok
from security import create_token

app = FastAPI(title="宠物商店 · 后台接口（C）", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc: HTTPException):
    """契约要求：错误也是 {code, message, data}，HTTP 状态码要真。"""
    return JSONResponse(
        status_code=exc.status_code,
        content={"code": exc.status_code, "message": str(exc.detail), "data": None},
    )


def _hash(raw: str) -> str:
    return bcrypt.hashpw(raw.encode(), bcrypt.gensalt()).decode()


SEED_PRODUCTS = [
    (1, "英短蓝猫幼猫", "3 个月，已驱虫", 128000, 3, 1),
    (1, "布偶猫妹妹", "双色，4 个月", 350000, 1, 1),
    (1, "中华田园猫", "橘白，1 岁", 0, 5, 1),
    (2, "柯基幼犬", "2 个月，公", 260000, 2, 1),
    (2, "金毛寻回犬", "3 个月，母", 180000, 0, 0),
    (2, "泰迪玩具犬", "棕色，4 个月", 150000, 4, 1),
    (2, "比熊犬", "白色，5 个月", 165000, 1, 1),
    (3, "荷兰侏儒兔", "灰白，2 个月", 28000, 6, 1),
    (3, "金丝熊仓鼠", "一对", 4500, 12, 1),
    (3, "玄凤鹦鹉", "手养，8 个月", 56000, 2, 1),
    (4, "猫用豆腐砂 10L", "原味，可冲厕所", 4590, 40, 1),
    (4, "狗粮 2kg（成犬）", "鸡肉味", 12800, 25, 1),
    (4, "猫爬架三层", "剑麻柱，60cm", 21900, 8, 1),
    (4, "宠物航空箱（中号）", "航空托运可用", 16900, 0, 0),
    (4, "猫咪智能饮水机", "2L 静音", 25900, 7, 1),
]


@app.on_event("startup")
def seed():
    Base.metadata.create_all(engine)
    with SessionLocal() as db:
        if db.scalar(select(User).limit(1)) is None:
            db.add_all(
                [
                    User(username="admin", password=_hash("secret123"), role="admin", nickname="店长"),
                    User(username="user1", password=_hash("pass123"), role="user", nickname="小测试"),
                ]
            )
        if db.scalar(select(Product).limit(1)) is None:
            db.add_all(
                [
                    Product(
                        category_id=cid,
                        name=name,
                        subtitle=sub,
                        price=price,
                        stock=stock,
                        status=status,
                        main_image=f"/uploads/{cid}-{i}.jpg",
                        description=sub,
                        created_at="2026-12-01T09:00:00Z",
                    )
                    for i, (cid, name, sub, price, stock, status) in enumerate(SEED_PRODUCTS, start=1)
                ]
            )
        db.commit()


@app.post("/api/auth/login")
def login(body: LoginIn):
    with SessionLocal() as db:
        user = db.scalar(select(User).where(User.username == body.username))
        if user is None or not bcrypt.checkpw(body.password.encode(), user.password.encode()):
            raise HTTPException(401, "用户名或密码错误")
        return ok(
            {
                "token": create_token(user),
                "user": {
                    "id": user.id,
                    "username": user.username,
                    "nickname": user.nickname,
                    "role": user.role,
                },
            }
        )


app.include_router(admin_products.router)
