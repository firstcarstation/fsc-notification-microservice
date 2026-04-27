from __future__ import annotations

import json
from typing import Any

import firebase_admin
from firebase_admin import credentials, messaging

from app.core.config import settings
from app.core.exceptions import AppException


def _get_app() -> firebase_admin.App:
    # Ensure singleton default app.
    try:
        return firebase_admin.get_app()
    except ValueError:
        pass

    cred = None
    if settings.FCM_SERVICE_ACCOUNT_JSON.strip():
        try:
            data = json.loads(settings.FCM_SERVICE_ACCOUNT_JSON)
        except json.JSONDecodeError as e:
            raise AppException("Invalid FCM_SERVICE_ACCOUNT_JSON", status_code=500) from e
        cred = credentials.Certificate(data)
    elif settings.FCM_SERVICE_ACCOUNT_PATH.strip():
        cred = credentials.Certificate(settings.FCM_SERVICE_ACCOUNT_PATH.strip())
    else:
        raise AppException("FCM Admin SDK not configured", status_code=500)

    return firebase_admin.initialize_app(cred)


def send_fcm_multicast(*, tokens: list[str], title: str, body: str, data: dict[str, Any] | None) -> str:
    if not tokens:
        raise AppException("No tokens", status_code=400)
    _get_app()
    msg = messaging.MulticastMessage(
        tokens=tokens,
        notification=messaging.Notification(title=title, body=body),
        data={k: str(v) for k, v in (data or {}).items()},
    )
    try:
        resp = messaging.send_each_for_multicast(msg)
    except Exception as e:
        raise AppException("FCM send failed", status_code=502) from e
    # Compact provider detail for logs.
    return f"success={resp.success_count} failure={resp.failure_count}"

