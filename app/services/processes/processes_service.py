"""Process list and process description (GET /processes, GET /processes/{processID})."""

from __future__ import annotations

from sqlalchemy.ext.asyncio import AsyncSession

from app.exceptions.base_exception import AppException
from app.constants import HttpStatusCodes
from app.parsers.response_parsers import process_description_to_dict, process_list_to_dict
from app.repository.process_repository import process_repository


async def list_processes(session: AsyncSession, base_url: str = "") -> dict:
    """Return list of available processes from DB."""
    prefix = base_url.rstrip("/") if base_url else ""
    processes = await process_repository.get_all(session)
    process_list = [
        {
            **p.to_dict(),
            "links": [
                {"rel": "self", "type": "application/json", "href": f"{prefix}/processes/{p.id}", "title": p.title},
            ],
        }
        for p in processes
    ]
    return process_list_to_dict(process_list, self_href=f"{prefix}/processes")


async def get_process_description(session: AsyncSession, process_id: str, base_url: str = "") -> dict:
    """Return full process description for the given processID."""
    prefix = base_url.rstrip("/") if base_url else ""
    process = await process_repository.get_by_id(session, process_id)
    if process is None:
        raise AppException(
            f"Process not found: {process_id}",
            status_code=HttpStatusCodes.NOT_FOUND.value,
        )
    return process_description_to_dict(
        process_id,
        title=process.title,
        description=process.description,
        version=process.version,
        job_control_options=process.job_control_options,
        output_transmission=process.output_transmission,
        inputs=process.inputs_schema,
        outputs=process.outputs_schema,
        links=[
            {"rel": "self", "type": "application/json", "href": f"{prefix}/processes/{process_id}", "title": process.title},
            {"rel": "execute", "type": "application/json", "href": f"{prefix}/processes/{process_id}/execution", "title": "Execute"},
        ],
    )
