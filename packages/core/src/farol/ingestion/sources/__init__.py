"""One adapter per public job source. Each one fetches raw JSON and parses it into JobIn."""

from collections.abc import Awaitable, Callable
from dataclasses import dataclass

import httpx

from farol.ingestion.models import JobIn


@dataclass(frozen=True)
class Source:
    name: str
    fetch: Callable[[httpx.AsyncClient], Awaitable[list[JobIn]]]
