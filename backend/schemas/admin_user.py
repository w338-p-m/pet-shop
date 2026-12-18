from datetime import datetime, timezone

from pydantic import BaseModel, field_serializer


class AdminUserOut(BaseModel):
    id: int
    username: str
    nickname: str
    phone: str | None = None
    role: str
    avatar: str | None = None
    created_at: datetime

    @field_serializer("created_at")
    def serialize_created_at(self, value: datetime) -> str:
        if value.tzinfo is None:
            value = value.replace(tzinfo=timezone.utc)
        return value.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")
