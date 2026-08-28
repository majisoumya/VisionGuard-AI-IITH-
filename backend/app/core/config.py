import os
from pathlib import Path
from functools import lru_cache
from typing import List, Union, Optional
from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

# Determine absolute path to backend/.env and root .env
_backend_dir = Path(__file__).resolve().parent.parent.parent
_env_files = [
    str(_backend_dir / ".env"),
    str(_backend_dir.parent / ".env"),
    ".env",
]


class Settings(BaseSettings):
    """
    Application configuration loaded from environment variables and/or .env file.
    """
    model_config = SettingsConfigDict(
        env_file=_env_files,
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False
    )

    APP_NAME: str = "VisionGuard AI"
    APP_ENV: str = "development"
    APP_VERSION: str = "0.1.0"
    DEBUG: bool = True
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    
    API_V1_PREFIX: str = "/api/v1"
    
    # CORS Origins
    CORS_ORIGINS: List[str] = [
        "*",
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:3000",
    ]
    
    # Upload and Processing Limits
    MAX_UPLOAD_SIZE_MB: int = 25
    ALLOWED_EXTENSIONS: List[str] = ["jpg", "jpeg", "png", "webp"]
    ALLOWED_MIME_TYPES: List[str] = ["image/jpeg", "image/png", "image/webp"]
    UPLOAD_DIR: str = "uploads"
    
    # Batch Processing Limits
    MAX_BATCH_SIZE: int = 20
    MAX_BATCH_TOTAL_SIZE_MB: int = 100

    # Supabase / Database Settings
    DATABASE_URL: str = "sqlite:///./visionguard.db"
    SUPABASE_URL: Optional[str] = None
    SUPABASE_KEY: Optional[str] = None
    SUPABASE_SERVICE_ROLE_KEY: Optional[str] = None

    @field_validator("CORS_ORIGINS", mode="before")
    @classmethod
    def assemble_cors_origins(cls, v: Union[str, List[str]]) -> List[str]:
        if isinstance(v, str) and not v.startswith("["):
            return [i.strip() for i in v.split(",") if i.strip()]
        return v

    @field_validator("DATABASE_URL", mode="before")
    @classmethod
    def normalize_database_url(cls, v: Optional[str]) -> str:
        if not v or not v.strip():
            v = "sqlite:///./visionguard.db"
        url = v.strip()
        # Normalize postgres:// to postgresql:// for SQLAlchemy 2.0+
        if url.startswith("postgres://"):
            url = url.replace("postgres://", "postgresql://", 1)
        elif url.startswith("sqlite:///./"):
            # Resolve relative SQLite path to backend directory
            backend_dir = Path(__file__).resolve().parent.parent.parent
            db_filename = url.replace("sqlite:///./", "")
            db_path = (backend_dir / db_filename).resolve()
            url = f"sqlite:///{db_path}"
        return url


def get_settings() -> Settings:
    """
    Returns Settings instance loaded dynamically.
    """
    return Settings()
