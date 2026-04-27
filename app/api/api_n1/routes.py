from fastapi import APIRouter

from app.api.api_n1.endpoints import internal, notifications, templates

api_router = APIRouter()
api_router.include_router(internal.router, prefix="/internal", tags=["internal"])
api_router.include_router(notifications.router, tags=["notifications"])
api_router.include_router(templates.router, tags=["templates"])

