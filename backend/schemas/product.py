from datetime import datetime, timezone

from pydantic import BaseModel, Field, field_serializer


class Category(BaseModel):
    id: int
    name: str
    sort: int
    icon: str


class Product(BaseModel):
    id: int
    category_id: int
    category_name: str
    name: str
    subtitle: str | None = None
    price: int = Field(description="Price in cents")
    stock: int
    sales: int
    main_image: str | None = None
    description: str | None = None
    status: int = Field(description="1 is active, 0 is inactive")
    created_at: datetime

    @field_serializer("created_at")
    def serialize_created_at(self, value: datetime) -> str:
        """Always expose an ISO 8601 UTC timestamp to the frontend."""

        if value.tzinfo is None:
            value = value.replace(tzinfo=timezone.utc)
        return value.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")
