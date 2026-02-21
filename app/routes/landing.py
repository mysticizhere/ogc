from __future__ import annotations

from fastapi import APIRouter, Request

from app.decorators import require_bearer_token
from app.services.processes import get_landing_page

router = APIRouter(tags=["Capabilities"])


@router.get("/")
@require_bearer_token()
async def get_landing(request: Request) -> dict:
    base_url = str(request.base_url).rstrip("/")
    return get_landing_page(base_url=base_url)
