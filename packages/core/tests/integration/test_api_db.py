from datetime import UTC, datetime

import httpx
from farol.api.app import create_app
from farol.api.deps import get_pool, rate_limit
from farol.ingestion.models import JobIn
from farol.ingestion.repository import JobRepository


async def test_api_against_real_database(pool):
    await JobRepository(pool).upsert_jobs(
        [
            JobIn(
                source="remotive",
                external_id="1",
                title="LLM Engineer",
                company="Acme",
                url="https://example.com/1",
                description_html="<p>evals</p>",
                description_text="evals",
                published_at=datetime(2026, 12, 1, tzinfo=UTC),
            )
        ]
    )
    app = create_app(with_lifespan=False)
    app.dependency_overrides[get_pool] = lambda: pool
    rate_limit.hits.clear()
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://t") as c:
        listed = (await c.get("/jobs", params={"q": "evals"})).json()
        assert [j["title"] for j in listed] == ["LLM Engineer"]
        detail = (await c.get(f"/jobs/{listed[0]['id']}")).json()
        assert detail["description_text"] == "evals"
        assert "description_html" not in detail
