"""Remotive public API. Terms: credit Remotive and link to the original post; max 4 calls/day."""

import httpx

from farol.ingestion.models import JobIn
from farol.ingestion.sources import Source
from farol.ingestion.text import html_to_text, parse_datetime_utc

URL = "https://remotive.com/api/remote-jobs"


def parse_remotive(payload: dict) -> list[JobIn]:
    jobs = []
    for job in payload.get("jobs", []):
        description = job.get("description") or ""
        jobs.append(
            JobIn(
                source="remotive",
                external_id=str(job["id"]),
                title=job["title"].strip(),
                company=job["company_name"].strip(),
                location=job.get("candidate_required_location") or None,
                url=job["url"],
                description_html=description,
                description_text=html_to_text(description),
                published_at=parse_datetime_utc(job.get("publication_date")),
            )
        )
    return jobs


def remotive_source(category: str) -> Source:
    async def fetch(client: httpx.AsyncClient) -> list[JobIn]:
        resp = await client.get(URL, params={"category": category})
        resp.raise_for_status()
        return parse_remotive(resp.json())

    return Source(name="remotive", fetch=fetch)
