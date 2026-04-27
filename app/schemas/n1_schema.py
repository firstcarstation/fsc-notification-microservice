from datetime import datetime
from typing import Any, Optional

from pydantic import BaseModel, ConfigDict, Field


class InternalSendRequest(BaseModel):
    user_id: str = Field(..., min_length=1)
    title: str
    body: str
    data: Optional[dict[str, Any]] = None


class InternalSendBulkRequest(BaseModel):
    user_ids: list[str] = Field(default_factory=list)
    title: str
    body: str
    data: Optional[dict[str, Any]] = None


class InternalSendResponse(BaseModel):
    notification_id: str
    status: str = "queued"


class NotificationOut(BaseModel):
    notification_id: str
    user_id: str
    title: str
    body: str
    data: Optional[dict[str, Any]] = None
    is_read: bool
    read_at: Optional[datetime] = None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)

    @classmethod
    def model_validate(cls, obj, **kwargs):  # type: ignore[override]
        # SQLAlchemy UUID → str for API output
        if hasattr(obj, "notification_id") and not isinstance(getattr(obj, "notification_id"), str):
            try:
                obj.notification_id = str(obj.notification_id)  # type: ignore[attr-defined]
            except Exception:
                pass
        return super().model_validate(obj, **kwargs)


class ListRequest(BaseModel):
    user_id: str
    page: int = 1
    limit: int = 20


class MarkReadRequest(BaseModel):
    user_id: str
    notification_ids: list[str] = Field(default_factory=list)


class UnreadCountResponse(BaseModel):
    user_id: str
    unread_count: int


class TemplateOut(BaseModel):
    template_key: str
    title: str
    body: str

    model_config = ConfigDict(from_attributes=True)


class TemplateUpdateRequest(BaseModel):
    template_key: str
    title: str
    body: str

