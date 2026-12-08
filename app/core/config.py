import os
from dataclasses import dataclass, field


def _parse_origins() -> list[str]:
    raw = os.getenv("CORS_ORIGINS", "http://localhost:3000,http://localhost:5173")
    return [origin.strip() for origin in raw.split(",") if origin.strip()]


@dataclass(frozen=True)
class Settings:
    app_name: str = "Expense Tracker Lite"
    api_v1_prefix: str = "/api/v1"
    database_url: str = field(default_factory=lambda: os.getenv("DATABASE_URL", ""))
    log_level: str = field(default_factory=lambda: os.getenv("LOG_LEVEL", "INFO"))
    cors_origins: list[str] = field(default_factory=_parse_origins)


settings = Settings()
