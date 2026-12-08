from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # API connections. On Supabase use the transaction pooler (port 6543).
    database_url: str = "postgresql://postgres:postgres@127.0.0.1:54322/postgres"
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
