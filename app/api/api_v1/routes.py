from fastapi import APIRouter

from app.api.api_v1.endpoints import health, notifications

api_router = APIRouter()
api_router.include_router(health.router, prefix="/notifications", tags=["health"])
api_router.include_router(notifications.router, prefix="/notifications", tags=["notifications"])
