# backend/app/config.py
# FIX v6.3.x:
# 1. Hapus semua hardcoded default credentials (password, secret key)
# 2. Update APP_VERSION ke 6.3.1
# 3. Tambah validasi wajib saat startup
# 4. Tambah REDIS_URL untuk masa depan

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

    # ── Database ──────────────────────────────────────────
    # WAJIB diisi di .env — tidak ada default
    DATABASE_URL: str
    DB_PASSWORD: str

    # ── Security ──────────────────────────────────────────
    # WAJIB diisi di .env — tidak ada default
    SECRET_KEY: str
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 1440  # 24 jam

    # ── API ───────────────────────────────────────────────
    ALLOWED_ORIGINS: str = "http://localhost:5173,http://localhost:80,http://localhost:7000,http://43.157.224.44"
    API_PREFIX: str = "/api/v1"
    
    # ── V7 External API Keys ──────────────────────────────
    COINGECKO_API_KEY: str = ""
    TWELVEDATA_API_KEY: str = ""
    SECTORS_API_KEY: str = ""
    DATASECTORS_API_KEY: str = ""

    # ── App ───────────────────────────────────────────────
    APP_NAME: str = "TianJi CaiShi"
    APP_VERSION: str = "7.0.0"  # V7 Upgrade
    DEBUG: bool = False

    # ── Email (opsional) ──────────────────────────────────
    SMTP_HOST: str = ""
    SMTP_PORT: int = 587
    SMTP_USER: str = ""
    SMTP_PASSWORD: str = ""
    FRONTEND_URL: str = "http://localhost:5173"  # URL frontend for email links

    # ── Redis (untuk masa depan) ──────────────────────────
    REDIS_URL: str = "redis://redis:6379"

    # ── Monitoring (opsional) ─────────────────────────────
    SENTRY_DSN: str = ""
    GOOGLE_ANALYTICS_ID: str = ""

    @property
    def allowed_origins_list(self) -> List[str]:
        return [o.strip() for o in self.ALLOWED_ORIGINS.split(",") if o.strip()]

    def validate_required(self) -> None:
        """Validasi field wajib — dipanggil saat startup."""
        errors = []
        if not self.SECRET_KEY:
            errors.append("SECRET_KEY wajib diisi di .env")
        if len(self.SECRET_KEY) < 32:
            errors.append(f"SECRET_KEY terlalu pendek ({len(self.SECRET_KEY)} char), minimum 32 karakter")
        if "change-this" in self.SECRET_KEY.lower():
            errors.append("SECRET_KEY masih menggunakan nilai default — ganti dengan key acak yang kuat")
        if not self.DATABASE_URL:
            errors.append("DATABASE_URL wajib diisi di .env")
        if "localhost" in self.ALLOWED_ORIGINS and not self.DEBUG:
            # Hanya warning, bukan error
            import logging
            logging.getLogger(__name__).warning(
                "⚠️  ALLOWED_ORIGINS mengandung localhost tapi DEBUG=False — "
                "pastikan ini intentional untuk production"
            )
        if errors:
            raise ValueError(
                "Konfigurasi tidak valid:\n" + "\n".join(f"  - {e}" for e in errors)
            )


settings = Settings()
