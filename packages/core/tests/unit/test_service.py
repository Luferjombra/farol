from datetime import UTC, datetime

import httpx
import pytest
import respx
from farol.ingestion.models import JobIn, SourceResult
from farol.ingestion.service import AllSourcesFailed, collect_all
from farol.ingestion.sources.greenhouse import greenhouse_source
from farol.ingestion.sources.remotive import URL as REMOTIVE_URL
from farol.ingestion.sources.remotive import remotive_source


class FakeRepo:
    def __init__(self) -> None:
        self.saved: list[JobIn] = []
        self.runs: dict[int, SourceResult] = {}

    async def start_run(self, source):
        run_id = len(self.runs) + 1
        self.runs[run_id] = None
        return run_id, datetime.now(UTC)

    async def finish_run(self, run_id, result):
        self.runs[run_id] = result

    async def upsert_jobs(self, jobs):
        self.saved.extend(jobs)
        return len(jobs), 0

    async def deactivate_missing(self, source, run_started_at):
        return 0


@respx.mock
async def test_one_failing_source_does_not_stop_the_others(load_fixture):
    respx.get(REMOTIVE_URL).mock(
        return_value=httpx.Response(200, json=load_fixture("remotive.json"))
    )
    # Greenhouse answers with a payload missing required keys: a parse error, not an HTTP error.
    respx.get("https://boards-api.greenhouse.io/v1/boards/acme").mock(
        return_value=httpx.Response(200, json={"name": "Acme"})
    )
    respx.get("https://boards-api.greenhouse.io/v1/boards/acme/jobs").mock(
        return_value=httpx.Response(200, json={"jobs": [{"id": 1}]})
    )
    repo = FakeRepo()
    async with httpx.AsyncClient() as client:
        results = await collect_all(
            repo, [remotive_source("software-dev"), greenhouse_source("acme")], client
        )

    by_source = {r.source: r for r in results}
    assert by_source["remotive"].status == "ok"
    assert by_source["remotive"].inserted == 2
    assert by_source["greenhouse:acme"].status == "error"
    assert "KeyError" in by_source["greenhouse:acme"].error
    assert all(r is not None for r in repo.runs.values()), "every run is closed"


@respx.mock
async def test_total_outage_raises_so_the_queue_retries():
    respx.get(REMOTIVE_URL).mock(return_value=httpx.Response(503))
    async with httpx.AsyncClient() as client:
        with pytest.raises(AllSourcesFailed):
            await collect_all(FakeRepo(), [remotive_source("software-dev")], client)
