from sqlalchemy.orm import Session

from fastapi import APIRouter, Depends

from app.api.deps import require_internal_api_key
from app.core.database.dependency import get_db
from app.schemas.n1_schema import (
    InternalSendBulkRequest,
    InternalSendRequest,
    InternalSendResponse,
)
from app.services.n1_service import create_in_app_notification

router = APIRouter()


@router.post("/send", response_model=InternalSendResponse)
def internal_send(
    payload: InternalSendRequest,
    db: Session = Depends(get_db),
    _ok: bool = Depends(require_internal_api_key),
) -> InternalSendResponse:
    del _ok
    n = create_in_app_notification(db, user_id=payload.user_id, title=payload.title, body=payload.body, data=payload.data)
    return InternalSendResponse(notification_id=n)


@router.post("/send-bulk", response_model=list[InternalSendResponse])
def internal_send_bulk(
    payload: InternalSendBulkRequest,
    db: Session = Depends(get_db),
    _ok: bool = Depends(require_internal_api_key),
) -> list[InternalSendResponse]:
    del _ok
    out: list[InternalSendResponse] = []
    for uid in payload.user_ids:
        nid = create_in_app_notification(db, user_id=uid, title=payload.title, body=payload.body, data=payload.data)
        out.append(InternalSendResponse(notification_id=nid))
    return out

