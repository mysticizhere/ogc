from __future__ import annotations

from fastapi import APIRouter, Depends, Request
from fastapi.responses import JSONResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.decorators import require_bearer_token
from app.repository.base import get_session
from app.validators import ExecuteRequestValidator, validate_process_id
from app.services.processes import execute_process

router = APIRouter(tags=["Execute"])


@router.post("/processes/{process_id}/execution")
@require_bearer_token()
async def execute(
    request: Request,
    process_id: str,
    session: AsyncSession = Depends(get_session),
) -> JSONResponse:
    validate_process_id(process_id)
    try:
        body = await request.json() if request.headers.get("content-type", "").strip().startswith("application/json") else None
    except Exception:
        body = None
    validated = ExecuteRequestValidator.validate_body(body)
    base_url = str(request.base_url).rstrip("/")

    data, status_code = await execute_process(
        session,
        process_id,
        inputs=validated.inputs,
        outputs=validated.outputs,
        response=validated.response,
        base_url=base_url,
    )
    return JSONResponse(content=data, status_code=status_code)
