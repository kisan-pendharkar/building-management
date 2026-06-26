"""Application configuration using pydantic-settings."""

from functools import lru_cache
from typing import List, Optional

from pydantic import AnyHttpUrl, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Central configuration loaded from environment variables / .env file."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # ---------------------------------------------------------------------------
    # Application
    # ---------------------------------------------------------------------------
    app_name: str = "Building Management System"
    version: str = "1.0.0"
    description: str = "A comprehensive building / society management platform."
    debug: bool = False
    environment: str = "development"  # development | staging | production

    # ---------------------------------------------------------------------------
    # Database
    # ---------------------------------------------------------------------------
    database_url: str = "postgresql+asyncpg://postgres:password@localhost:5432/building_management"
    db_pool_size: int = 10
    db_max_overflow: int = 20
    db_pool_timeout: int = 30
    db_echo: bool = False  # set True only for deep SQL debugging

    # ---------------------------------------------------------------------------
    # JWT / Security
    # ---------------------------------------------------------------------------
    secret_key: str = "change-this-secret-key-in-production-minimum-32-characters"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    refresh_token_expire_days: int = 7

    # ---------------------------------------------------------------------------
    # Redis
    # ---------------------------------------------------------------------------
    redis_url: str = "redis://localhost:6379/0"
    redis_max_connections: int = 20

    # ---------------------------------------------------------------------------
    # Celery
    # ---------------------------------------------------------------------------
    celery_broker_url: str = "amqp://guest:guest@localhost:5672//"
    celery_result_backend: str = "redis://localhost:6379/1"
    celery_task_serializer: str = "json"
    celery_result_serializer: str = "json"
    celery_accept_content: List[str] = ["json"]
    celery_timezone: str = "Asia/Kolkata"

    # ---------------------------------------------------------------------------
    # Email (SMTP)
    # ---------------------------------------------------------------------------
    smtp_host: str = "smtp.gmail.com"
    smtp_port: int = 587
    smtp_user: str = ""
    smtp_password: str = ""
    email_from: str = "noreply@buildingmanagement.com"
    email_from_name: str = "Building Management System"
    email_use_tls: bool = True

    # ---------------------------------------------------------------------------
    # AWS / S3
    # ---------------------------------------------------------------------------
    aws_access_key: str = ""
    aws_secret_key: str = ""
    s3_bucket: str = "building-management-uploads"
    aws_region: str = "ap-south-1"

    # ---------------------------------------------------------------------------
    # File Uploads
    # ---------------------------------------------------------------------------
    upload_dir: str = "uploads"
    max_file_size: int = 10 * 1024 * 1024  # 10 MB
    allowed_image_types: List[str] = ["image/jpeg", "image/png", "image/webp"]
    allowed_doc_types: List[str] = ["application/pdf", "image/jpeg", "image/png"]

    # ---------------------------------------------------------------------------
    # CORS
    # ---------------------------------------------------------------------------
    allowed_origins: str = "http://localhost:3000,http://localhost:5173"

    @property
    def cors_origins(self) -> List[str]:
        """Return parsed list of allowed CORS origins."""
        return [o.strip() for o in self.allowed_origins.split(",") if o.strip()]

    # ---------------------------------------------------------------------------
    # Rate Limiting
    # ---------------------------------------------------------------------------
    rate_limit_default: str = "100/minute"
    rate_limit_auth: str = "10/minute"

    # ---------------------------------------------------------------------------
    # Pagination defaults
    # ---------------------------------------------------------------------------
    default_page_size: int = 20
    max_page_size: int = 100

    @field_validator("environment")
    @classmethod
    def validate_environment(cls, v: str) -> str:
        allowed = {"development", "staging", "production", "testing"}
        if v not in allowed:
            raise ValueError(f"environment must be one of {allowed}")
        return v

    @property
    def is_production(self) -> bool:
        return self.environment == "production"

    @property
    def is_testing(self) -> bool:
        return self.environment == "testing"


@lru_cache()
def get_settings() -> Settings:
    """Return cached settings singleton."""
    return Settings()


settings = get_settings()
