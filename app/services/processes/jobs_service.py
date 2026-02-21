"""Job list and job status (GET /jobs, GET /jobs/{jobID})."""

from __future__ import annotations

from sqlalchemy.ext.asyncio import AsyncSession

from app.exceptions.base_exception import AppException
from app.constants import HttpStatusCodes
from app.parsers.response_parsers import job_list_to_dict, job_status_to_dict
from app.repository.job_repository import job_repository


async def list_jobs(session: AsyncSession, base_url: str = "") -> dict:
    """Return list of jobs from DB."""
    prefix = base_url.rstrip("/") if base_url else ""
    jobs = await job_repository.get_all(session)
    job_list = [
        {
            "jobID": j.id,
            "processID": j.process_id,
            "status": j.status,
            "links": [
                {"rel": "self", "type": "application/json", "href": f"{prefix}/jobs/{j.id}"},
                {"rel": "results", "type": "application/json", "href": f"{prefix}/jobs/{j.id}/results"},
            ],
        }
        for j in jobs
    ]
    return job_list_to_dict(job_list, self_href=f"{prefix}/jobs")


async def get_job_status(session: AsyncSession, job_id: str, base_url: str = "") -> dict:
    """Return status of a single job."""
    job = await job_repository.get_by_id(session, job_id)
    if job is None:
        raise AppException(
            f"Job not found: {job_id}",
            status_code=HttpStatusCodes.NOT_FOUND.value,
        )
    prefix = base_url.rstrip("/") if base_url else ""
    return job_status_to_dict(
        job_id,
        status=job.status,
        process_id=job.process_id,
        created=job.created.isoformat().replace("+00:00", "Z") if job.created else None,
        started=job.started.isoformat().replace("+00:00", "Z") if job.started else None,
        finished=job.finished.isoformat().replace("+00:00", "Z") if job.finished else None,
        updated=job.updated.isoformat().replace("+00:00", "Z") if job.updated else None,
        progress=job.progress,
        message=job.message,
        links=[
            {"rel": "self", "type": "application/json", "href": f"{prefix}/jobs/{job_id}"},
            {"rel": "results", "type": "application/json", "href": f"{prefix}/jobs/{job_id}/results"},
        ],
    )
