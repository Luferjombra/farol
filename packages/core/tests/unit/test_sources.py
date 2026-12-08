from datetime import UTC, datetime, timedelta, timezone

from farol.ingestion.sources.greenhouse import parse_greenhouse
from farol.ingestion.sources.remotive import parse_remotive


def test_remotive_normalizes_fields(load_fixture):
    first, second = parse_remotive(load_fixture("remotive.json"))
    assert first.source == "remotive"
    assert first.external_id == "2001234"
    assert first.title == "Senior AI Engineer"
    assert first.description_text == "Build LLM features.\n- Python\n- RAG & evals"
    # Remotive dates come without an offset: stored as UTC, never as the session time zone.
    assert first.published_at == datetime(2026, 12, 1, 10, 15, tzinfo=UTC)


def test_remotive_tolerates_missing_fields(load_fixture):
    _, second = parse_remotive(load_fixture("remotive.json"))
    assert second.published_at is None
    assert second.location is None
    assert second.description_text == ""


def test_greenhouse_unescapes_html_and_uses_first_published(load_fixture):
    first, second = parse_greenhouse("acme", "Acme Inc.", load_fixture("greenhouse_jobs.json"))
    assert first.source == "greenhouse:acme"
    assert first.company == "Acme Inc."
    assert first.description_text == "Work on agents.\n- MCP"
    assert first.published_at == datetime(2026, 11, 20, 12, tzinfo=timezone(timedelta(hours=-5)))
    # updated_at is not a publication date
    assert second.published_at is None
    assert second.location is None


def test_content_hash_changes_only_with_content(load_fixture):
    job, _ = parse_remotive(load_fixture("remotive.json"))
    same = job.model_copy(update={"url": "https://elsewhere"})
    changed = job.model_copy(update={"description_text": "new text"})
    assert job.content_hash == same.content_hash
    assert job.content_hash != changed.content_hash
