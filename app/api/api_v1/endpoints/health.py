from fastapi import APIRouter

from app.core.config import settings
from app.schemas.notification_schema import HealthResponse

router = APIRouter()


@router.get("/health", response_model=HealthResponse)
def health() -> HealthResponse:
    return HealthResponse(service=settings.APP_NAME)
