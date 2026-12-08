from fastapi.testclient import TestClient

from farol.api import create_app


def test_health():
    client = TestClient(create_app(use_lifespan=False))
    assert client.get("/health").json() == {"status": "ok"}
