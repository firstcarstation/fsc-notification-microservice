from sqlalchemy.orm import Session

from fastapi import APIRouter, Depends

from app.api.deps import require_internal_api_key
from app.core.database.dependency import get_db
from app.schemas.n1_schema import TemplateOut, TemplateUpdateRequest
from app.services.n1_service import list_templates, upsert_template

router = APIRouter()


@router.get("/templates", response_model=list[TemplateOut])
def templates_list(db: Session = Depends(get_db)) -> list[TemplateOut]:
    rows = list_templates(db)
    return [TemplateOut.model_validate(r, from_attributes=True) for r in rows]


@router.post("/templates/update", response_model=dict)
def templates_update(
    payload: TemplateUpdateRequest,
    db: Session = Depends(get_db),
    _ok: bool = Depends(require_internal_api_key),
) -> dict:
    del _ok
    upsert_template(db, template_key=payload.template_key, title=payload.title, body=payload.body)
    return {"message": "ok"}

