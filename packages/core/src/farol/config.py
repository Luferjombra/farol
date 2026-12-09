from functools import lru_cache
from urllib.parse import quote

from pydantic import model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # API connections. On Supabase use the transaction pooler (port 6543).
    database_url: str = "postgresql://postgres:postgres@127.0.0.1:54322/postgres"
    # Alternative to DATABASE_URL: only the password is secret, the rest is config.
    db_host: str | None = None
    db_user: str | None = None
    db_port: int = 6543
    db_name: str = "postgres"
    db_password: str | None = None
    # Queue worker connection. On Supabase use the session pooler (port 5432),
    # because the worker holds long-lived connections. Defaults to database_url.
    worker_database_url: str | None = None
    # Run the queue worker inside the API process (one Render service).
    run_worker: bool = False

    # Comma-separated Greenhouse board tokens, e.g. "gitlab,stripe".
    greenhouse_boards: str = ""
    # Remotive category, e.g. "software-dev". Empty disables the source.
    remotive_category: str = "software-dev"

    # Comma-separated API keys. Empty disables auth (local development).
    api_keys: str = ""
    # Requests per minute per client on public endpoints.
    rate_limit_per_minute: int = 60
    cors_origins: str = "http://localhost:3000"

    @model_validator(mode="after")
    def _build_database_url(self) -> "Settings":
        if self.db_password and self.db_host and self.db_user:
            password = quote(self.db_password, safe="")
            self.database_url = f"postgresql://{self.db_user}:{password}@{self.db_host}:{self.db_port}/{self.db_name}"
        return self

    @property
    def worker_dsn(self) -> str:
        return self.worker_database_url or self.database_url

    @property
    def api_key_set(self) -> set[str]:
        return {k.strip() for k in self.api_keys.split(",") if k.strip()}

    @property
    def greenhouse_board_list(self) -> list[str]:
        return [b.strip() for b in self.greenhouse_boards.split(",") if b.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
