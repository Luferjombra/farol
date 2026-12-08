"""Collect from every source; one failing source never stops the others."""

import logging
from typing import Protocol

import httpx

from farol.ingestion.models import JobIn, SourceResult
from farol.ingestion.sources import Source

log = logging.getLogger("farol.ingestion")

USER_AGENT = "farol-bot/0.1 (+https://github.com/Luferjombra/farol)"


class Repository(Protocol):
    async def start_run(self, source: str): ...
    async def finish_run(self, run_id: int, result: SourceResult) -> None: ...
    async def upsert_jobs(self, jobs: list[JobIn]) -> tuple[int, int]: ...
    async def deactivate_missing(self, source: str, run_started_at) -> int: ...


class AllSourcesFailed(RuntimeError):
    pass


async def collect_source(
    repo: Repository, client: httpx.AsyncClient, source: Source
) -> SourceResult:
    run_id, started_at = await repo.start_run(source.name)
    try:
        jobs = await source.fetch(client)
        inserted, updated = await repo.upsert_jobs(jobs)
        deactivated = await repo.deactivate_missing(source.name, started_at) if jobs else 0
        result = SourceResult(
            source=source.name,
            status="ok",
            fetched=len(jobs),
            inserted=inserted,
            updated=updated,
            deactivated=deactivated,
        )
    except Exception as exc:  # noqa: BLE001 - isolate every failure per source
        log.exception("source %s failed", source.name)
        result = SourceResult(
            source=source.name, status="error", error=f"{type(exc).__name__}: {exc}"[:500]
        )
    await repo.finish_run(run_id, result)
    return result


async def collect_all(
    repo: Repository, sources: list[Source], client: httpx.AsyncClient | None = None
) -> list[SourceResult]:
    """Run every source. Raises AllSourcesFailed so the task queue retries a total outage."""
    owns_client = client is None
    client = client or httpx.AsyncClient(headers={"User-Agent": USER_AGENT}, timeout=30)
    try:
        results = [await collect_source(repo, client, s) for s in sources]
    finally:
        if owns_client:
            await client.aclose()
    if results and all(r.status == "error" for r in results):
        raise AllSourcesFailed([r.error for r in results])
    return results
