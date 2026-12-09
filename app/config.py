from __future__ import annotations

from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "LeadFlow"
    database_path: Path = Path("data/leadflow.db")
    admin_username: str = "admin"
    admin_password: str = "change-me"
    telegram_bot_token: str = ""
    manager_chat_id: int | None = None

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")


@lru_cache
def get_settings() -> Settings:
    return Settings()

