from __future__ import annotations

import uuid

from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.exceptions import AppException
from app.models.notification_log_model import NotificationLog
from app.models.push_token_model import PushToken
from app.providers import fcm as fcm_provider
from app.providers import fcm_admin as fcm_admin_provider
from app.schemas.notification_schema import NotificationSendRequest, NotificationSendResponse
from app.services.n1_service import create_in_app_notification


def _persist(
    db: Session,
    *,
    user_id: str | None,
    channel: str,
    title: str,
    body: str,
    data: dict | None,
    status: str,
    provider_detail: str | None,
) -> NotificationLog:
    row = NotificationLog(
        log_id=uuid.uuid4(),
        user_id=user_id,
        channel=channel,
        title=title,
        body=body,
        data=data,
        status=status,
        provider_detail=provider_detail,
    )
    db.add(row)
    db.commit()
    db.refresh(row)
    return row


def send_notification(db: Session, payload: NotificationSendRequest) -> NotificationSendResponse:
    if payload.user_id:
        try:
            create_in_app_notification(
                db,
                user_id=payload.user_id,
                title=payload.title,
                body=payload.body,
                data=payload.data,
            )
        except Exception:
            # In-app row is best-effort; push / logs still proceed.
            pass

    if payload.channel == "push":
        tokens = list(payload.tokens or [])
        if payload.user_id and not tokens:
            rows = (
                db.query(PushToken)
                .filter(PushToken.user_id == payload.user_id, PushToken.is_active.is_(True))
                .order_by(PushToken.updated_at.desc().nullslast(), PushToken.created_at.desc())
                .limit(20)
                .all()
            )
            tokens = [r.token for r in rows if r.token]

        if (settings.FCM_SERVICE_ACCOUNT_JSON.strip() or settings.FCM_SERVICE_ACCOUNT_PATH.strip()) and tokens:
            try:
                detail = fcm_admin_provider.send_fcm_multicast(
                    tokens=tokens,
                    title=payload.title,
                    body=payload.body,
                    data=payload.data,
                )
                row = _persist(
                    db,
                    user_id=payload.user_id,
                    channel="push",
                    title=payload.title,
                    body=payload.body,
                    data=payload.data,
                    status="sent",
                    provider_detail=detail[:4000],
                )
                return NotificationSendResponse(log_id=str(row.log_id), status="sent", message="Delivered via FCM (Admin)")
            except AppException:
                raise
            except Exception as e:
                row = _persist(
                    db,
                    user_id=payload.user_id,
                    channel="push",
                    title=payload.title,
                    body=payload.body,
                    data=payload.data,
                    status="failed",
                    provider_detail=str(e)[:4000],
                )
                raise AppException("FCM send failed", status_code=502) from e

        if settings.FCM_SERVER_KEY.strip() and tokens:
            try:
                detail = fcm_provider.send_fcm_multicast(
                    tokens=tokens,
                    title=payload.title,
                    body=payload.body,
                    data=payload.data,
                )
                row = _persist(
                    db,
                    user_id=payload.user_id,
                    channel="push",
                    title=payload.title,
                    body=payload.body,
                    data=payload.data,
                    status="sent",
                    provider_detail=detail[:4000],
                )
                return NotificationSendResponse(log_id=str(row.log_id), status="sent", message="Delivered via FCM")
            except AppException as e:
                row = _persist(
                    db,
                    user_id=payload.user_id,
                    channel="push",
                    title=payload.title,
                    body=payload.body,
                    data=payload.data,
                    status="failed",
                    provider_detail=e.message,
                )
                raise
        row = _persist(
            db,
            user_id=payload.user_id,
            channel="push",
            title=payload.title,
            body=payload.body,
            data=payload.data,
            status="simulated",
            provider_detail="No FCM configured or no registered tokens; logged only",
        )
        return NotificationSendResponse(
            log_id=str(row.log_id),
            status="simulated",
            message="No FCM configured or no tokens; notification logged only",
        )

    if payload.channel == "email":
        row = _persist(
            db,
            user_id=payload.user_id,
            channel="email",
            title=payload.title,
            body=payload.body,
            data=payload.data,
            status="stub",
            provider_detail="Email provider not wired; extend with SES/SendGrid",
        )
        return NotificationSendResponse(log_id=str(row.log_id), status="stub", message="Email channel stub")

    row = _persist(
        db,
        user_id=payload.user_id,
        channel="sms",
        title=payload.title,
        body=payload.body,
        data=payload.data,
        status="stub",
        provider_detail="SMS provider not wired; extend with Twilio etc.",
    )
    return NotificationSendResponse(log_id=str(row.log_id), status="stub", message="SMS channel stub")


def list_recent_logs(db: Session, limit: int = 50) -> list[NotificationLog]:
    return db.query(NotificationLog).order_by(NotificationLog.created_at.desc()).limit(limit).all()
