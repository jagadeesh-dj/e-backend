from pydantic_settings import BaseSettings, SettingsConfigDict
from functools import lru_cache
from typing import Literal


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore",  # Ignore extra environment variables like system DEBUG
    )

    # ── App ──────────────────────────────────────────────
    APP_NAME: str = "EcommerceAPI"
    APP_VERSION: str = "1.0.0"
    ENVIRONMENT: Literal["development", "staging", "production"] = "development"
    APP_DEBUG: bool = False
    API_PREFIX: str = "/api/v1"
    ALLOWED_ORIGINS: list[str] = ["*"]

    @property
    def DEBUG(self) -> bool:
        """DEBUG property that uses APP_DEBUG to avoid conflict with system DEBUG env var."""
        return self.APP_DEBUG

    # ── Database ─────────────────────────────────────────
    DB_HOST: str = "localhost"
    DB_PORT: int = 3306
    DB_USER: str = "root"
    DB_PASSWORD: str = "root"
    DB_NAME: str = "ecommerce"
    DB_POOL_SIZE: int = 20
    DB_MAX_OVERFLOW: int = 40
    DB_POOL_RECYCLE: int = 3600

    @property
    def DATABASE_URL(self) -> str:
        use_sqlite = False
        if use_sqlite:
            return f"sqlite+aiosqlite:///./{self.DB_NAME}.db"
        return (
            f"mysql+aiomysql://{self.DB_USER}:{self.DB_PASSWORD}"
            f"@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}"
        )

    # ── Redis ─────────────────────────────────────────────
    REDIS_HOST: str = "localhost"
    REDIS_PORT: int = 6379
    REDIS_DB: int = 0
    REDIS_PASSWORD: str | None = None
    CACHE_TTL: int = 300               # 5 minutes default TTL

    @property
    def REDIS_URL(self) -> str:
        auth = f":{self.REDIS_PASSWORD}@" if self.REDIS_PASSWORD else ""
        return f"redis://{auth}{self.REDIS_HOST}:{self.REDIS_PORT}/{self.REDIS_DB}"

    # ── JWT ───────────────────────────────────────────────
    SECRET_KEY: str = "dev-secret-key-min-32-chars-for-security"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 120
    REFRESH_TOKEN_EXPIRE_DAYS: int = 30

    # ── S3 / Storage ──────────────────────────────────────
    AWS_ACCESS_KEY_ID: str | None = None
    AWS_SECRET_ACCESS_KEY: str | None = None
    AWS_S3_BUCKET: str | None = None
    AWS_S3_REGION: str = "ap-south-1"

    # ── Email ─────────────────────────────────────────────
    SMTP_HOST: str = "smtp.gmail.com"
    SMTP_PORT: int = 587
    SMTP_USER: str | None = None
    SMTP_PASSWORD: str | None = None
    EMAIL_FROM: str = "noreply@ecommerce.com"

    # ── Payments ──────────────────────────────────────────
    STRIPE_SECRET_KEY: str | None = None
    STRIPE_WEBHOOK_SECRET: str | None = None
    RAZORPAY_KEY_ID: str = "rzp_test_SRO65xHBTJrpTk"
    RAZORPAY_KEY_SECRET: str = "D8tp4rNtEWwRyqQg365f08WT"

    # ── Celery ────────────────────────────────────────────
    CELERY_BROKER_URL: str = "redis://localhost:6379/1"
    CELERY_RESULT_BACKEND: str = "redis://localhost:6379/2"

    # ── Rate Limiting ─────────────────────────────────────
    RATE_LIMIT_PER_MINUTE: int = 60

    # ── Super Admin ───────────────────────────────────────
    SUPERADMIN_EMAIL: str = "superadmin@ecommerce.com"
    SUPERADMIN_PASSWORD: str = "Superadmin@123"
    SUPERADMIN_FIRST_NAME: str = "Super"
    SUPERADMIN_LAST_NAME: str = "Admin"

    # ── Upload Settings ─────────────────────────────────────
    UPLOAD_DIR: str = "uploads"
    AVATAR_DIR: str = "avatars"
    MAX_FILE_SIZE: int = 5 * 1024 * 1024  # 5MB
    ALLOWED_IMAGE_TYPES: list[str] = ["image/jpeg", "image/png", "image/webp", "image/gif"]

    # ── Customization Upload Settings ─────────────────────────────────────
    CUSTOMIZATION_UPLOAD_DIR: str = "custom_designs"
    MAX_CUSTOM_ASSET_SIZE: int = 10 * 1024 * 1024  # 10MB
    ALLOWED_CUSTOM_ASSET_TYPES: list[str] = ["image/jpeg", "image/png", "image/webp", "image/svg+xml"]

    # ── Monitoring ────────────────────────────────────────
    SENTRY_DSN: str | None = None


@lru_cache
def get_settings() -> Settings:
    return Settings()

settings = get_settings()