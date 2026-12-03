"""Application settings, read from environment variables."""

import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    app_name: str = os.getenv("APP_NAME", "Task Manager")
    database_url: str = os.getenv("DATABASE_URL", "sqlite:///./tasks.db")


settings = Settings()
