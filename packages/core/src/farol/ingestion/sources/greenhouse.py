"""Greenhouse public Job Board API (boards-api.greenhouse.io), one source per board."""

import httpx

from farol.ingestion.models import JobIn
from farol.ingestion.sources import Source
from farol.ingestion.text import html_to_text, parse_datetime_utc

BOARD_URL = "https://boards-api.greenhouse.io/v1/boards/{board}"
JOBS_URL = BOARD_URL + "/jobs"


def parse_greenhouse(board: str, company: str, payload: dict) -> list[JobIn]:
    jobs = []
    for job in payload.get("jobs", []):
        content = job.get("content") or ""
        jobs.append(
            JobIn(
                source=f"greenhouse:{board}",
                external_id=str(job["id"]),
                title=job["title"].strip(),
                company=company,
                location=(job.get("location") or {}).get("name") or None,
                url=job["absolute_url"],
                description_html=content,
                description_text=html_to_text(content),
                # updated_at is not a publication date; use first_published only when present.
                published_at=parse_datetime_utc(job.get("first_published")),
            )
        )
    return jobs


def greenhouse_source(board: str) -> Source:
    async def fetch(client: httpx.AsyncClient) -> list[JobIn]:
        board_resp = await client.get(BOARD_URL.format(board=board))
        company = board_resp.json().get("name", board) if board_resp.is_success else board
        resp = await client.get(JOBS_URL.format(board=board), params={"content": "true"})
        resp.raise_for_status()
        return parse_greenhouse(board, company, resp.json())

    return Source(name=f"greenhouse:{board}", fetch=fetch)
