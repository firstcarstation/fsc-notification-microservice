from datetime import datetime
from typing import Any, Literal, Optional

from pydantic import BaseModel, ConfigDict, Field


Channel = Literal["push", "email", "sms"]


class NotificationSendRequest(BaseModel):
    """Dispatch a notification; for push, provide FCM device token(s) or delivery is simulated."""

    channel: Channel
    user_id: Optional[str] = Field(None, description="Target user (for audit; token resolution is future work)")
    title: str
    body: str
    data: Optional[dict[str, Any]] = None
    tokens: list[str] = Field(default_factory=list, description="FCM registration tokens for push")


class NotificationSendResponse(BaseModel):
    log_id: str
    status: str
    message: str


class NotificationLogOut(BaseModel):
    log_id: str
    user_id: Optional[str] = None
    channel: str
    title: str
    body: str
    data: Optional[dict[str, Any]] = None
    status: str
    provider_detail: Optional[str] = None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)

    @classmethod
    def model_validate(cls, obj, **kwargs):  # type: ignore[override]
        # SQLAlchemy UUID → str for API output
        if hasattr(obj, "log_id") and not isinstance(getattr(obj, "log_id"), str):
            try:
                obj.log_id = str(obj.log_id)  # type: ignore[attr-defined]
            except Exception:
                pass
        return super().model_validate(obj, **kwargs)


class HealthResponse(BaseModel):
    status: str = "ok"
    service: str


class PushTokenRegisterRequest(BaseModel):
    token: str = Field(..., min_length=10)
    device_id: str = Field(..., min_length=4)
    platform: str = Field(..., min_length=2, max_length=20)


class PushTokenUnregisterRequest(BaseModel):
    device_id: Optional[str] = None
    token: Optional[str] = None
