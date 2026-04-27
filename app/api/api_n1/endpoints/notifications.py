from sqlalchemy.orm import Session

from fastapi import APIRouter, Depends

from app.core.database.dependency import get_db
from app.schemas.n1_schema import ListRequest, MarkReadRequest, NotificationOut, UnreadCountResponse
from app.services.n1_service import list_notifications, mark_read, unread_count

router = APIRouter()


@router.post("/list", response_model=list[NotificationOut])
def n1_list(payload: ListRequest, db: Session = Depends(get_db)) -> list[NotificationOut]:
    rows = list_notifications(db, user_id=payload.user_id, page=payload.page, limit=payload.limit)
    return [NotificationOut.model_validate(r, from_attributes=True) for r in rows]


@router.post("/mark-read", response_model=dict)
def n1_mark_read(payload: MarkReadRequest, db: Session = Depends(get_db)) -> dict:
    n = mark_read(db, user_id=payload.user_id, notification_ids=payload.notification_ids)
    return {"updated_count": n}


@router.get("/unread-count/{user_id}", response_model=UnreadCountResponse)
def n1_unread(user_id: str, db: Session = Depends(get_db)) -> UnreadCountResponse:
    return UnreadCountResponse(user_id=user_id, unread_count=unread_count(db, user_id=user_id))

