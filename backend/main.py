from contextlib import asynccontextmanager
import os
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from starlette.exceptions import HTTPException as StarletteHTTPException

from routers import (
    admin_orders,
    admin_products,
    admin_users,
    auth,
    cart,
    health,
    orders,
    products,
    upload,
)
from seed import init_database


BASE_DIR = Path(__file__).resolve().parent
ALLOWED_ORIGINS = [
    origin.strip()
    for origin in os.getenv(
        "ALLOWED_ORIGINS",
        ",".join(
            [
                "http://localhost:5173",
                "http://127.0.0.1:5173",
                "http://localhost:5175",
                "http://127.0.0.1:5175",
            ]
        ),
    ).split(",")
    if origin.strip()
]

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Create SQLite tables and seed products before accepting requests."""

    init_database()
    yield


# Create the application that Uvicorn loads through "main:app".
app = FastAPI(
    title="宠物商店 API",
    version="1.10.0",
    description="宠物商店用户端与后台商品管理统一后端。",
    lifespan=lifespan,
)

# Vite normally runs on port 5173 during local development.
# These origins let the frontend call this backend from a browser.
app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=ALLOWED_ORIGINS != ["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Serve local product placeholder images without relying on an external CDN.
upload.UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
app.mount(
    "/static",
    StaticFiles(directory=BASE_DIR / "static"),
    name="static",
)
app.mount(
    "/uploads",
    StaticFiles(directory=upload.UPLOAD_DIR),
    name="uploads",
)

app.include_router(health.router)
app.include_router(products.router)
app.include_router(auth.router)
app.include_router(cart.router)
app.include_router(orders.router)
app.include_router(admin_orders.router)
app.include_router(admin_products.router)
app.include_router(admin_users.router)
app.include_router(upload.router)


@app.get("/")
def root():
    """Give a friendly message when the backend root URL is opened."""

    return {"message": "Pet Store API"}


@app.exception_handler(StarletteHTTPException)
async def http_error_handler(
    request: Request,
    exc: StarletteHTTPException,
) -> JSONResponse:
    """Convert HTTP errors to the shared {code, message, data} envelope."""

    message = exc.detail if isinstance(exc.detail, str) else "请求失败"
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "code": exc.status_code,
            "message": message,
            "data": None,
        },
        headers=exc.headers,
    )


@app.exception_handler(RequestValidationError)
async def validation_error_handler(
    request: Request,
    exc: RequestValidationError,
) -> JSONResponse:
    """Return field-level validation details with HTTP status 422."""

    def field_name(location: tuple) -> str:
        parts = list(location)
        if parts and parts[0] in {"body", "query", "path", "header"}:
            parts = parts[1:]
        if not parts or all(isinstance(part, int) for part in parts):
            return "body"
        return ".".join(str(part) for part in parts)

    errors = [
        {
            "field": field_name(error["loc"]),
            "message": error["msg"],
        }
        for error in exc.errors()
    ]
    return JSONResponse(
        status_code=422,
        content={
            "code": 422,
            "message": "请求参数错误",
            "data": {"errors": errors},
        },
    )
