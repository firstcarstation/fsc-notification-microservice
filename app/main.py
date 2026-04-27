from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.api.api_v1.routes import api_router
from app.api.api_n1.routes import api_router as api_n1_router
from app.core.config import settings
from app.core.exceptions import AppException
from app.core.logging import configure_logging


def create_app() -> FastAPI:
    configure_logging()
    app = FastAPI(title=settings.APP_NAME, version=settings.APP_VERSION)

    @app.exception_handler(AppException)
    async def app_exc(_request: Request, exc: AppException) -> JSONResponse:
        return JSONResponse(status_code=exc.status_code, content={"error": exc.message})

    app.include_router(api_router, prefix="/api/v1")
    app.include_router(api_n1_router, prefix="/api/n1")
    return app


app = create_app()
