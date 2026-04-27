from fastapi import APIRouter, Depends, Header, Query
from sqlalchemy.orm import Session

from app.api.deps import require_internal_api_key
from app.core.database.dependency import get_db
from app.core.exceptions import AppException
from app.models.push_token_model import PushToken
from app.schemas.notification_schema import (
    NotificationLogOut,
    NotificationSendRequest,
    NotificationSendResponse,
    PushTokenRegisterRequest,
    PushTokenUnregisterRequest,
)
from app.services.notification_service import list_recent_logs, send_notification

router = APIRouter()


@router.post("/send", response_model=NotificationSendResponse)
def send_notification_endpoint(
    payload: NotificationSendRequest,
    db: Session = Depends(get_db),
    _authorized: bool = Depends(require_internal_api_key),
) -> NotificationSendResponse:
    del _authorized
    return send_notification(db=db, payload=payload)


@router.get("/logs", response_model=list[NotificationLogOut])
def list_logs_endpoint(
    db: Session = Depends(get_db),
    _authorized: bool = Depends(require_internal_api_key),
    limit: int = Query(50, ge=1, le=200),
) -> list[NotificationLogOut]:
    del _authorized
    rows = list_recent_logs(db=db, limit=limit)
    out: list[NotificationLogOut] = []
    for r in rows:
        d = NotificationLogOut.model_validate(r, from_attributes=True).model_dump()
        d["log_id"] = str(getattr(r, "log_id"))
        out.append(NotificationLogOut(**d))
    return out


@router.post("/push/register")
def register_push_token(
    payload: PushTokenRegisterRequest,
    db: Session = Depends(get_db),
    _authorized: bool = Depends(require_internal_api_key),
    x_user_id: str | None = Header(default=None, alias="X-User-Id"),
) -> dict:
    del _authorized
    if not x_user_id:
        raise AppException("Unauthorized", status_code=401)
    token = payload.token.strip()
    device_id = payload.device_id.strip()
    platform = payload.platform.strip().lower()
    if not token or not device_id:
        raise AppException("Invalid", status_code=400)

    # Upsert by token.
    row = db.query(PushToken).filter(PushToken.token == token).first()
    if row is None:
        row = PushToken(user_id=x_user_id, device_id=device_id, platform=platform, token=token, is_active=True)
        db.add(row)
    else:
        row.user_id = x_user_id
        row.device_id = device_id
        row.platform = platform
        row.is_active = True
    db.commit()
    return {"status": "ok"}


@router.post("/push/unregister")
def unregister_push_token(
    payload: PushTokenUnregisterRequest,
    db: Session = Depends(get_db),
    _authorized: bool = Depends(require_internal_api_key),
    x_user_id: str | None = Header(default=None, alias="X-User-Id"),
) -> dict:
    del _authorized
    if not x_user_id:
        raise AppException("Unauthorized", status_code=401)

    q = db.query(PushToken).filter(PushToken.user_id == x_user_id)
    if payload.token:
        q = q.filter(PushToken.token == payload.token.strip())
    if payload.device_id:
        q = q.filter(PushToken.device_id == payload.device_id.strip())

    rows = q.limit(50).all()
    for r in rows:
        r.is_active = False
    db.commit()
    return {"status": "ok", "disabled": len(rows)}
