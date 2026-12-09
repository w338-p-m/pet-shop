"""请求体与统一响应。

契约：统一返回 {code, message, data}；金额用「分」；字段用 snake_case。
"""
from pydantic import BaseModel, Field


def ok(data=None, message: str = "ok") -> dict:
    return {"code": 0, "message": message, "data": data}


class ProductIn(BaseModel):
    """新增/编辑共用。前端传 category_id（snake_case），展示层再转 categoryId。"""

    category_id: int = Field(gt=0)
    name: str = Field(min_length=1, max_length=100)
    price: int = Field(ge=0, description="单位：分")
    stock: int = Field(ge=0)
    subtitle: str | None = None
    main_image: str | None = None
    description: str | None = None
    status: int = Field(default=1, ge=0, le=1)


class StatusIn(BaseModel):
    status: int = Field(ge=0, le=1)


class LoginIn(BaseModel):
    username: str
    password: str
