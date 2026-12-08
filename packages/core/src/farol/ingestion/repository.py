"""All SQL for jobs and ingestion runs lives here."""

from datetime import datetime

from psycopg_pool import AsyncConnectionPool

from farol.ingestion.models import Job, JobIn, JobSummary, SourceResult

_UPSERT = """
with prev as (
    select content_hash from jobs where source = %(source)s and external_id = %(external_id)s
)
insert into jobs (source, external_id, title, company, location, url, description_html,
                  description_text, content_hash, published_at)
values (%(source)s, %(external_id)s, %(title)s, %(company)s, %(location)s, %(url)s,
        %(description_html)s, %(description_text)s, %(content_hash)s, %(published_at)s)
on conflict (source, external_id) do update set
    title = excluded.title,
    company = excluded.company,
    location = excluded.location,
    url = excluded.url,
    description_html = excluded.description_html,
    description_text = excluded.description_text,
    content_hash = excluded.content_hash,
    published_at = coalesce(excluded.published_at, jobs.published_at),
    last_seen_at = now(),
    is_active = true
returning (select content_hash from prev) as prev_hash, content_hash
"""

_SUMMARY_COLUMNS = "id, source, title, company, location, url, published_at, is_active"


class JobRepository:
    def __init__(self, pool: AsyncConnectionPool) -> None:
        self.pool = pool

    async def start_run(self, source: str) -> tuple[int, datetime]:
        async with self.pool.connection() as conn:
            cur = await conn.execute(
                "insert into ingestion_runs (source) values (%s) returning id, started_at",
                (source,),
            )
            row = await cur.fetchone()
        return row["id"], row["started_at"]

    async def finish_run(self, run_id: int, result: SourceResult) -> None:
        async with self.pool.connection() as conn:
            await conn.execute(
                """update ingestion_runs set finished_at = now(), status = %(status)s,
                   fetched = %(fetched)s, inserted = %(inserted)s, updated = %(updated)s,
                   deactivated = %(deactivated)s, error = %(error)s where id = %(id)s""",
                {**result.model_dump(), "id": run_id},
            )

    async def upsert_jobs(self, jobs: list[JobIn]) -> tuple[int, int]:
        """Insert or update jobs in one transaction. Returns (inserted, content_changed)."""
        inserted = updated = 0
        async with self.pool.connection() as conn, conn.transaction():
            for job in jobs:
                cur = await conn.execute(_UPSERT, job.model_dump())
                row = await cur.fetchone()
                if row["prev_hash"] is None:
                    inserted += 1
                elif row["prev_hash"] != row["content_hash"]:
                    updated += 1
        return inserted, updated

    async def deactivate_missing(self, source: str, run_started_at: datetime) -> int:
        """Jobs of a source not seen in this run were closed."""
        async with self.pool.connection() as conn:
            cur = await conn.execute(
                """update jobs set is_active = false
                   where source = %s and is_active and last_seen_at < %s""",
                (source, run_started_at),
            )
            return cur.rowcount

    async def list_jobs(self, limit: int, query: str | None, active_only: bool) -> list[JobSummary]:
        where, params = [], {"limit": limit}
        if active_only:
            where.append("is_active")
        if query:
            where.append("search @@ websearch_to_tsquery('simple', %(query)s)")
            params["query"] = query
        sql = f"select {_SUMMARY_COLUMNS} from jobs"
        if where:
            sql += " where " + " and ".join(where)
        sql += " order by published_at desc nulls last, id desc limit %(limit)s"
        async with self.pool.connection() as conn:
            cur = await conn.execute(sql, params)
            return [JobSummary(**row) for row in await cur.fetchall()]

    async def get_job(self, job_id: int) -> Job | None:
        async with self.pool.connection() as conn:
            cur = await conn.execute(
                f"""select {_SUMMARY_COLUMNS}, description_text, first_seen_at, last_seen_at
                    from jobs where id = %s""",
                (job_id,),
            )
            row = await cur.fetchone()
        return Job(**row) if row else None
