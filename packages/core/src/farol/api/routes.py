from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query

from farol.api.deps import get_job_repository, rate_limit, require_api_key
from farol.ingestion.models import Job, JobSummary
from farol.ingestion.repository import JobRepository

router = APIRouter(dependencies=[Depends(require_api_key), Depends(rate_limit)])
Repo = Annotated[JobRepository, Depends(get_job_repository)]


@router.get("/jobs", response_model=list[JobSummary], tags=["jobs"])
async def list_jobs(
    repo: Repo,
    limit: int = Query(20, ge=1, le=100),
    q: str | None = Query(None, max_length=200, description="Full-text search"),
    active_only: bool = True,
) -> list[JobSummary]:
    return await repo.list_jobs(limit=limit, query=q, active_only=active_only)


@router.get("/jobs/{job_id}", response_model=Job, tags=["jobs"])
async def get_job(job_id: int, repo: Repo) -> Job:
    job = await repo.get_job(job_id)
    if job is None:
        raise HTTPException(404, "job not found")
    return job
