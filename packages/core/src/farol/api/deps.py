import time
from collections import defaultdict, deque
from typing import Annotated

from fastapi import Depends, HTTPException, Request, Security, status
from fastapi.security import APIKeyHeader
from psycopg_pool import AsyncConnectionPool

from farol.config import Settings, get_settings
from farol.ingestion.repository import JobRepository

SettingsDep = Annotated[Settings, Depends(get_settings)]


def get_pool(request: Request) -> AsyncConnectionPool:
    return request.app.state.pool


def get_job_repository(pool: Annotated[AsyncConnectionPool, Depends(get_pool)]) -> JobRepository:
    return JobRepository(pool)


_api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)


def require_api_key(
    settings: SettingsDep, key: Annotated[str | None, Security(_api_key_header)]
) -> None:
    """When API_KEYS is set, every protected route needs one of them (the portfolio holds one)."""
    if settings.api_key_set and key not in settings.api_key_set:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "invalid or missing API key")


class RateLimiter:
    """Sliding one-minute window per client. In memory: fine for a single instance."""

    def __init__(self) -> None:
        self.hits: dict[str, deque[float]] = defaultdict(deque)

    def __call__(self, request: Request, settings: SettingsDep) -> None:
        client = request.headers.get("x-forwarded-for", "").split(",")[0].strip() or (
            request.client.host if request.client else "unknown"
        )
        now = time.monotonic()
        window = self.hits[client]
        while window and now - window[0] > 60:
            window.popleft()
        if len(window) >= settings.rate_limit_per_minute:
            raise HTTPException(status.HTTP_429_TOO_MANY_REQUESTS, "rate limit exceeded")
        window.append(now)


rate_limit = RateLimiter()
