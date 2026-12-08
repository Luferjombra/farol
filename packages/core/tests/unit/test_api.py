from datetime import UTC, datetime

from farol.api.app import create_app
from farol.api.deps import get_job_repository, rate_limit
from farol.config import Settings, get_settings
from farol.ingestion.models import JobSummary
from fastapi.testclient import TestClient

JOB = JobSummary(
    id=1,
    source="remotive",
    title="AI Engineer",
    company="Acme",
    location=None,
    url="https://example.com/1",
    published_at=datetime(2026, 12, 1, tzinfo=UTC),
    is_active=True,
)


class StubRepo:
    async def list_jobs(self, limit, query, active_only):
        return [JOB]

    async def get_job(self, job_id):
        return None


def make_client(**settings) -> TestClient:
    app = create_app(with_lifespan=False)
    app.dependency_overrides[get_job_repository] = StubRepo
    app.dependency_overrides[get_settings] = lambda: Settings(**settings)
    rate_limit.hits.clear()
    return TestClient(app)


def test_health():
    assert make_client().get("/health").json() == {"status": "ok"}


def test_list_jobs_without_keys_configured():
    resp = make_client().get("/jobs")
    assert resp.status_code == 200
    assert resp.json()[0]["title"] == "AI Engineer"


def test_api_key_required_when_configured():
    client = make_client(api_keys="secret")
    assert client.get("/jobs").status_code == 401
    assert client.get("/jobs", headers={"X-API-Key": "secret"}).status_code == 200


def test_rate_limit():
    client = make_client(rate_limit_per_minute=2)
    codes = [client.get("/jobs").status_code for _ in range(3)]
    assert codes == [200, 200, 429]


def test_missing_job_is_404():
    assert make_client().get("/jobs/999").status_code == 404
