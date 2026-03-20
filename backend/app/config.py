from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import List
import os


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # Database
    DATABASE_URL: str = "postgresql://tianji_user:password@localhost:5432/tianji_caishi"
    DB_PASSWORD: str = "password"

    # Security
    SECRET_KEY: str = "change-this-secret-key-in-production-minimum-32-chars"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 1440  # 24 jam

    # CORS
    ALLOWED_ORIGINS: str = "http://localhost:5173,http://localhost:80,http://localhost"

    # App
    APP_NAME: str = "TianJi CaiShi"
    APP_VERSION: str = "6.1.0"
    API_PREFIX: str = "/api/v1"
    DEBUG: bool = False

    # Email (opsional)
    SMTP_HOST: str = ""
    SMTP_PORT: int = 587
    SMTP_USER: str = ""
    SMTP_PASSWORD: str = ""

    # Payment (opsional)
    PAYMENT_API_KEY: str = ""
    PAYMENT_WEBHOOK_SECRET: str = ""

    # Monitoring (opsional)
    SENTRY_DSN: str = ""
    GOOGLE_ANALYTICS_ID: str = ""

    @property
    def allowed_origins_list(self) -> List[str]:
        return [o.strip() for o in self.ALLOWED_ORIGINS.split(",") if o.strip()]


settings = Settings()
