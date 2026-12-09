from typing import Generic, TypeVar

from pydantic import BaseModel


T = TypeVar("T")


class ApiResponse(BaseModel, Generic[T]):
    """All successful API responses use the same envelope."""

    code: int = 0
    message: str = "success"
    data: T


class ListData(BaseModel, Generic[T]):
    """Pagination fields shared by every list endpoint."""

    items: list[T]
    total: int
    page: int
    size: int
