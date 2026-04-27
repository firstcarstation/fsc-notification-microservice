from functools import lru_cache
from typing import Literal

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # Ignore unrelated env vars (e.g. AWS_*), so shared .env edits don't crash the service.
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    APP_ENV: Literal["local", "dev", "prod"] = "local"
    APP_NAME: str = "fsc-notification-microservice"
    APP_VERSION: str = "0.1.0"
    DATABASE_URL: str

    # Service-to-service auth (gateway & other MS should send this header)
    INTERNAL_API_KEY: str = ""

    # Optional: Firebase Cloud Messaging (legacy HTTP API) server key
    FCM_SERVER_KEY: str = ""
    FCM_SEND_URL: str = "https://fcm.googleapis.com/fcm/send"

    # Preferred: Firebase Admin SDK (service account)
    # Provide one of:
    # - FCM_SERVICE_ACCOUNT_PATH=.../firebase-admin.json
    # - FCM_SERVICE_ACCOUNT_JSON={"type":"service_account",...}
    FCM_SERVICE_ACCOUNT_PATH: str = ""
    FCM_SERVICE_ACCOUNT_JSON: str = ""

    HTTP_CLIENT_TIMEOUT_SEC: float = 20.0


@lru_cache
def get_settings() -> Settings:
    return Settings()  # type: ignore[arg-type]


settings = get_settings()
