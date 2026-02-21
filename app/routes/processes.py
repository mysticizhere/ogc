from __future__ import annotations

from fastapi import APIRouter, Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.decorators import require_bearer_token
from app.repository.base import get_session
from app.validators import validate_process_id
from app.services.processes import get_process_description, list_processes

router = APIRouter(tags=["ProcessList", "ProcessDescription"])


@router.get("/processes")
@require_bearer_token()
async def get_processes(
    request: Request,
    session: AsyncSession = Depends(get_session),
) -> dict:
    base_url = str(request.base_url).rstrip("/")
    return await list_processes(session, base_url=base_url)


@router.get("/processes/{process_id}")
@require_bearer_token()
async def get_process(
    request: Request,
    process_id: str,
    session: AsyncSession = Depends(get_session),
) -> dict:
    validate_process_id(process_id)
    base_url = str(request.base_url).rstrip("/")
    return await get_process_description(session, process_id, base_url=base_url)
