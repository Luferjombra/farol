import hashlib
from datetime import datetime

from pydantic import BaseModel, computed_field


class JobIn(BaseModel):
    """A job post normalized from any source."""

    source: str
    external_id: str
    title: str
    company: str
    location: str | None = None
    url: str
    description_html: str
    description_text: str
    published_at: datetime | None = None

    @computed_field  # type: ignore[prop-decorator]
    @property
    def content_hash(self) -> str:
        """Changes only when content changes; later stages re-extract and re-embed on change."""
        raw = "\x1f".join([self.title, self.company, self.location or "", self.description_text])
        return hashlib.sha256(raw.encode()).hexdigest()


class JobSummary(BaseModel):
    id: int
    source: str
    title: str
    company: str
    location: str | None
    url: str
    published_at: datetime | None
    is_active: bool


class Job(JobSummary):
    description_text: str
    first_seen_at: datetime
    last_seen_at: datetime


class SourceResult(BaseModel):
    source: str
    status: str  # "ok" | "error"
    fetched: int = 0
    inserted: int = 0
    updated: int = 0
    deactivated: int = 0
    error: str | None = None
