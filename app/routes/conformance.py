from __future__ import annotations

from fastapi import APIRouter, Request

from app.decorators import require_bearer_token
from app.services.processes import get_conformance

router = APIRouter(tags=["ConformanceDeclaration"])


@router.get("/conformance")
@require_bearer_token()
async def get_conformance_classes(request: Request) -> dict:
    return get_conformance()
