"""Task queue on Postgres (Procrastinate). No Redis.

Run a standalone worker:  procrastinate --app=farol.tasks.app worker
Or set RUN_WORKER=true to run it inside the API process.
"""

import procrastinate

from farol.config import get_settings
from farol.db import create_pool
from farol.ingestion.registry import configured_sources
from farol.ingestion.repository import JobRepository
from farol.ingestion.service import collect_all

app = procrastinate.App(
    connector=procrastinate.PsycopgConnector(conninfo=get_settings().worker_dsn),
)


@app.periodic(cron="0 6,18 * * *", periodic_id="collect_jobs")
@app.task(
    name="collect_jobs",
    queue="ingestion",
    retry=procrastinate.RetryStrategy(max_attempts=3, wait=600),
)
async def collect_jobs(timestamp: int) -> list[dict]:
    settings = get_settings()
    pool = create_pool(settings.database_url, min_size=1, max_size=2)
    await pool.open()
    try:
        results = await collect_all(JobRepository(pool), configured_sources(settings))
    finally:
        await pool.close()
    return [r.model_dump() for r in results]
