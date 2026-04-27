from __future__ import annotations

import uuid
from datetime import datetime, timezone
from typing import Any

from sqlalchemy import func
from sqlalchemy.orm import Session

from app.models.notification_model import Notification
from app.models.notification_template_model import NotificationTemplate


def create_in_app_notification(
    db: Session, *, user_id: str, title: str, body: str, data: dict[str, Any] | None
) -> str:
    row = Notification(user_id=user_id, title=title, body=body, data=data or None)
    db.add(row)
    db.commit()
    db.refresh(row)
    return str(row.notification_id)


def list_notifications(db: Session, *, user_id: str, page: int, limit: int) -> list[Notification]:
    q = db.query(Notification).filter(Notification.user_id == user_id).order_by(Notification.created_at.desc())
    p = max(page, 1)
    l = min(max(limit, 1), 200)
    return q.offset((p - 1) * l).limit(l).all()


def mark_read(db: Session, *, user_id: str, notification_ids: list[str]) -> int:
    if not notification_ids:
        return 0
    rows = (
        db.query(Notification)
        .filter(Notification.user_id == user_id, Notification.notification_id.in_(notification_ids))
        .all()
    )
    now = datetime.now(timezone.utc)
    n = 0
    for r in rows:
        if not r.is_read:
            r.is_read = True
            r.read_at = now
            n += 1
    db.commit()
    return n


def unread_count(db: Session, *, user_id: str) -> int:
    return int(db.query(func.count()).select_from(Notification).filter(Notification.user_id == user_id, Notification.is_read.is_(False)).scalar() or 0)


def list_templates(db: Session) -> list[NotificationTemplate]:
    return db.query(NotificationTemplate).order_by(NotificationTemplate.template_key.asc()).all()


def upsert_template(db: Session, *, template_key: str, title: str, body: str) -> None:
    row = db.query(NotificationTemplate).filter(NotificationTemplate.template_key == template_key).first()
    if row is None:
        row = NotificationTemplate(template_key=template_key, title=title, body=body)
        db.add(row)
    else:
        row.title = title
        row.body = body
    db.commit()

