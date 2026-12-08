"""Run a collection right away, bypassing the queue: `python -m farol.collect_now`."""

import asyncio
import json

from farol.config import get_settings
from farol.db import create_pool
from farol.ingestion.registry import configured_sources
from farol.ingestion.repository import JobRepository
from farol.ingestion.service import collect_all


async def main() -> None:
    settings = get_settings()
    pool = create_pool(settings.database_url)
    await pool.open()
    try:
        results = await collect_all(JobRepository(pool), configured_sources(settings))
        print(json.dumps([r.model_dump() for r in results], indent=2))
    finally:
        await pool.close()


if __name__ == "__main__":
    asyncio.run(main())
