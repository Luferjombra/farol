from datetime import UTC, datetime

from farol.ingestion.models import JobIn, SourceResult
from farol.ingestion.repository import JobRepository


def job(external_id: str, text: str = "Build RAG systems with Python") -> JobIn:
    return JobIn(
        source="remotive",
        external_id=external_id,
        title=f"AI Engineer {external_id}",
        company="Acme",
        url=f"https://example.com/{external_id}",
        description_html=f"<p>{text}</p>",
        description_text=text,
        published_at=datetime(2026, 12, int(external_id), tzinfo=UTC),
    )


async def test_upsert_is_idempotent_and_detects_changes(pool):
    repo = JobRepository(pool)
    assert await repo.upsert_jobs([job("1"), job("2")]) == (2, 0)
    assert await repo.upsert_jobs([job("1"), job("2")]) == (0, 0)
    assert await repo.upsert_jobs([job("1", "Now with agents"), job("2")]) == (0, 1)
    assert len(await repo.list_jobs(limit=10, query=None, active_only=False)) == 2


async def test_jobs_missing_from_a_run_are_deactivated(pool):
    repo = JobRepository(pool)
    await repo.upsert_jobs([job("1"), job("2")])
    _, started = await repo.start_run("remotive")
    await repo.upsert_jobs([job("1")])
    assert await repo.deactivate_missing("remotive", started) == 1
    active = await repo.list_jobs(limit=10, query=None, active_only=True)
    assert [j.title for j in active] == ["AI Engineer 1"]


async def test_full_text_search_and_ordering(pool):
    repo = JobRepository(pool)
    await repo.upsert_jobs([job("1", "kubernetes"), job("2", "python rag"), job("3", "python")])
    found = await repo.list_jobs(limit=10, query="python", active_only=True)
    assert [j.title for j in found] == ["AI Engineer 3", "AI Engineer 2"]


async def test_ingestion_run_is_recorded(pool):
    repo = JobRepository(pool)
    run_id, _ = await repo.start_run("remotive")
    await repo.finish_run(
        run_id, SourceResult(source="remotive", status="ok", fetched=3, inserted=3)
    )
    async with pool.connection() as conn:
        row = await (await conn.execute("select * from ingestion_runs")).fetchone()
    assert row["status"] == "ok" and row["inserted"] == 3 and row["finished_at"] is not None
