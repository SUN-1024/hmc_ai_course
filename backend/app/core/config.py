from __future__ import annotations

import os
from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path
from typing import List


BASE_DIR = Path(__file__).resolve().parent.parent


def _get_env(name: str, default: str) -> str:
    return os.getenv(name, default)


def _get_int_env(name: str, default: int) -> int:
    value = os.getenv(name)
    if value is None:
        return default
    try:
        return int(value)
    except ValueError:
        return default


def _get_list_env(name: str, default: List[str]) -> List[str]:
    value = os.getenv(name)
    if not value:
        return list(default)
    return [item.strip() for item in value.split(",") if item.strip()]


def _get_path_env(name: str, default_relative: str) -> Path:
    value = os.getenv(name)
    if value:
        return Path(value)
    return (BASE_DIR.parent / default_relative).resolve()


DEFAULT_CORS_ORIGINS = ["http://localhost:5173"]
DEFAULT_DB_PATH = (Path(__file__).resolve().parent.parent.parent / "storage" / "ai-course.db")


@dataclass
class Settings:
    project_name: str = "AI Lab Platform"
    api_v1_prefix: str = "/api/v1"
    database_url: str = f"sqlite:///{DEFAULT_DB_PATH}"
    jwt_secret_key: str = "change_me"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 60 * 24
    file_storage_root: Path = Path("/data/ai-course")
    temp_storage_root: Path = Path("/data/ai-course-temp")
    cors_origins: List[str] = field(default_factory=lambda: DEFAULT_CORS_ORIGINS.copy())

    @classmethod
    def from_env(cls) -> "Settings":
        file_storage_root = _get_path_env("FILE_STORAGE_ROOT", "storage/ai-course")
        temp_storage_root = _get_path_env("TEMP_STORAGE_ROOT", "storage/ai-course-temp")
        settings = cls(
            project_name=_get_env("PROJECT_NAME", cls.project_name),
            api_v1_prefix=_get_env("API_V1_PREFIX", cls.api_v1_prefix),
            database_url=_get_env("DATABASE_URL", cls.database_url),
            jwt_secret_key=_get_env("JWT_SECRET_KEY", cls.jwt_secret_key),
            jwt_algorithm=_get_env("JWT_ALGORITHM", cls.jwt_algorithm),
            access_token_expire_minutes=_get_int_env(
                "ACCESS_TOKEN_EXPIRE_MINUTES", cls.access_token_expire_minutes
            ),
            file_storage_root=file_storage_root,
            temp_storage_root=temp_storage_root,
            cors_origins=_get_list_env("CORS_ORIGINS", DEFAULT_CORS_ORIGINS),
        )

        settings.file_storage_root.mkdir(parents=True, exist_ok=True)
        settings.temp_storage_root.mkdir(parents=True, exist_ok=True)
        return settings


@lru_cache()
def get_settings() -> Settings:
    return Settings.from_env()
