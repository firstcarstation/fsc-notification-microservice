from __future__ import annotations

import json
from typing import Any

import httpx

from app.core.config import settings
from app.core.exceptions import AppException


def send_fcm_multicast(*, tokens: list[str], title: str, body: str, data: dict[str, Any] | None) -> str:
    key = settings.FCM_SERVER_KEY.strip()
    if not key or not tokens:
        raise AppException("FCM not configured or no tokens", status_code=400)

    payload: dict[str, Any] = {
        "registration_ids": tokens,
        "notification": {"title": title, "body": body},
        "priority": "high",
    }
    if data:
        payload["data"] = {k: str(v) for k, v in data.items()}

    headers = {"Authorization": f"key={key}", "Content-Type": "application/json"}
    try:
        with httpx.Client(timeout=settings.HTTP_CLIENT_TIMEOUT_SEC) as client:
            r = client.post(settings.FCM_SEND_URL, headers=headers, content=json.dumps(payload))
    except httpx.RequestError as e:
        raise AppException("FCM request failed", status_code=502) from e

    detail = r.text[:2000] if r.text else ""
    if r.status_code >= 400:
        raise AppException(f"FCM error: {detail}", status_code=502)
    return detail
