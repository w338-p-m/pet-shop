from typing import Literal

from pydantic import BaseModel, Field


class AdminProductCreate(BaseModel):
    """Fields allowed when an administrator creates a product."""

    category_id: int = Field(ge=1)
    name: str = Field(min_length=1, max_length=100)
    subtitle: str | None = Field(default=None, max_length=200)
    price: int = Field(ge=0, description="Price in cents")
    stock: int = Field(ge=0)
    main_image: str | None = Field(default=None, max_length=255)
    description: str | None = None
    status: Literal[0, 1] = 1


class AdminProductUpdate(AdminProductCreate):
    """The edit dialog submits every editable product field."""


class ProductStatusUpdate(BaseModel):
    status: Literal[0, 1]
