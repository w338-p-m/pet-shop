from datetime import datetime, timezone

from pydantic import BaseModel, Field, field_serializer


class OrderCreateRequest(BaseModel):
    receiver_name: str = Field(min_length=1, max_length=50)
    receiver_phone: str = Field(min_length=1, max_length=20)
    receiver_address: str = Field(min_length=1, max_length=200)
    remark: str | None = Field(default=None, max_length=200)


class OrderItemOut(BaseModel):
    product_id: int | None
    product_name: str
    product_image: str | None = None
    price: int = Field(description="Snapshot price in cents")
    quantity: int
    subtotal: int = Field(description="Snapshot subtotal in cents")


class OrderOut(BaseModel):
    id: int
    order_no: str
    total_amount: int = Field(description="Total amount in cents")
    status: int
    receiver_name: str
    receiver_phone: str
    receiver_address: str
    remark: str | None = None
    created_at: datetime
    paid_at: datetime | None = None
    items: list[OrderItemOut]

    @field_serializer("created_at", "paid_at")
    def serialize_time(self, value: datetime | None) -> str | None:
        if value is None:
            return None
        if value.tzinfo is None:
            value = value.replace(tzinfo=timezone.utc)
        return value.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")
