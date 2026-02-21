"""Process execution and job results (POST execution, GET results, DELETE dismiss)."""

from __future__ import annotations

from sqlalchemy.ext.asyncio import AsyncSession

from app.exceptions.base_exception import AppException
from app.constants import HttpStatusCodes
from app.parsers.response_parsers import (
    execute_async_to_dict,
    execute_sync_to_dict,
    results_to_dict,
)
from app.repository.job_repository import job_repository
from app.repository.process_repository import process_repository


async def execute_process(
    session: AsyncSession,
    process_id: str,
    *,
    inputs: dict,
    outputs: dict,
    response: str = "document",
    base_url: str = "",
) -> tuple[dict, int]:
    """
    Execute a process. Returns (response_dict, status_code).
    200 = sync (response=raw), 201 = async (response=document).
    """
    exists = await process_repository.exists(session, process_id)
    if not exists:
        raise AppException(
            f"Process not found: {process_id}",
            status_code=HttpStatusCodes.NOT_FOUND.value,
        )

    prefix = base_url.rstrip("/") if base_url else ""
    requested = list(outputs.keys()) if outputs else None

    if response == "raw":
        result_outputs = {k: v for k, v in inputs.items() if not outputs or k in outputs}
        return execute_sync_to_dict(result_outputs), 200

    job = await job_repository.create(
        session,
        process_id=process_id,
        inputs=inputs,
        requested_outputs=requested,
    )
    await session.flush()

    # Simulate completion: set result and status
    result_outputs = {k: v for k, v in inputs.items()}
    await job_repository.set_result(session, job.id, result_outputs)

    status_url = f"{prefix}/jobs/{job.id}"
    results_url = f"{prefix}/jobs/{job.id}/results"
    return execute_async_to_dict(job.id, status_url, results_url), 201


async def get_job_results(session: AsyncSession, job_id: str, base_url: str = "") -> dict:
    """Return results of a finished job."""
    job = await job_repository.get_by_id(session, job_id)
    if job is None:
        raise AppException(
            f"Job not found: {job_id}",
            status_code=HttpStatusCodes.NOT_FOUND.value,
        )
    if job.status == "running":
        raise AppException(
            "Job still running",
            status_code=HttpStatusCodes.BAD_REQUEST.value,
        )
    prefix = base_url.rstrip("/") if base_url else ""
    outputs = job.result_outputs or {}
    return results_to_dict(
        job_id,
        outputs=outputs,
        links=[{"rel": "self", "type": "application/json", "href": f"{prefix}/jobs/{job_id}/results"}],
    )


async def dismiss_job(session: AsyncSession, job_id: str, base_url: str = "") -> dict:
    """Cancel/remove a job (set status to dismissed)."""
    job = await job_repository.set_dismissed(session, job_id)
    if job is None:
        raise AppException(
            f"Job not found: {job_id}",
            status_code=HttpStatusCodes.NOT_FOUND.value,
        )
    prefix = base_url.rstrip("/") if base_url else ""
    return {
        "jobID": job_id,
        "status": "dismissed",
        "links": [
            {"rel": "self", "type": "application/json", "href": f"{prefix}/jobs/{job_id}"},
        ],
    }
