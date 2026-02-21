from __future__ import annotations

from fastapi import APIRouter, Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.decorators import require_bearer_token
from app.repository.base import get_session
from app.validators import validate_job_id
from app.services.processes import get_job_results, get_job_status, list_jobs
from app.services.processes.execution_service import dismiss_job

router = APIRouter(tags=["JobList", "Status", "Result", "Dismiss"])


@router.get("/jobs")
@require_bearer_token()
async def get_jobs(
    request: Request,
    session: AsyncSession = Depends(get_session),
) -> dict:
    base_url = str(request.base_url).rstrip("/")
    return await list_jobs(session, base_url=base_url)


@router.get("/jobs/{job_id}")
@require_bearer_token()
async def get_status(
    request: Request,
    job_id: str,
    session: AsyncSession = Depends(get_session),
) -> dict:
    validate_job_id(job_id)
    base_url = str(request.base_url).rstrip("/")
    return await get_job_status(session, job_id, base_url=base_url)


@router.delete("/jobs/{job_id}")
@require_bearer_token()
async def dismiss(
    request: Request,
    job_id: str,
    session: AsyncSession = Depends(get_session),
) -> dict:
    validate_job_id(job_id)
    base_url = str(request.base_url).rstrip("/")
    return await dismiss_job(session, job_id, base_url=base_url)


@router.get("/jobs/{job_id}/results")
@require_bearer_token()
async def get_result(
    request: Request,
    job_id: str,
    session: AsyncSession = Depends(get_session),
) -> dict:
    validate_job_id(job_id)
    base_url = str(request.base_url).rstrip("/")
    return await get_job_results(session, job_id, base_url=base_url)
