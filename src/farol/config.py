from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = "postgresql://farol:farol@localhost:5432/farol"
    redis_url: str = "redis://localhost:6379"
    # Empresas com board público no Greenhouse, separadas por vírgula (ex.: "gitlab,stripe")
    greenhouse_boards: str = ""
    # Categoria da API pública da Remotive (ex.: "software-dev")
    remotive_categoria: str = "software-dev"
    cors_origins: str = "http://localhost:3000"


@lru_cache
def get_settings() -> Settings:
    return Settings()
