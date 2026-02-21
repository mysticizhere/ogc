"""Request validators for OGC API - Processes endpoints."""

from __future__ import annotations

import re
import typing as t

from pydantic import BaseModel, Field

from app.exceptions.base_exception import AppException
from app.constants import HttpStatusCodes

PROCESS_ID_PATTERN = re.compile(r"^[a-zA-Z0-9_-]+$")
JOB_ID_PATTERN = re.compile(r"^[a-zA-Z0-9_-]+$")


def validate_process_id(process_id: str) -> str:
    if not process_id or not PROCESS_ID_PATTERN.match(process_id):
        raise AppException(
            "Invalid processID",
            status_code=HttpStatusCodes.BAD_REQUEST.value,
        )
    return process_id


def validate_job_id(job_id: str) -> str:
    if not job_id or not JOB_ID_PATTERN.match(job_id):
        raise AppException(
            "Invalid jobID",
            status_code=HttpStatusCodes.BAD_REQUEST.value,
        )
    return job_id


class ExecuteRequestValidator(BaseModel):
    inputs: dict[str, t.Any] = Field(default_factory=dict, description="Process inputs")
    outputs: dict[str, t.Any] = Field(default_factory=dict, description="Requested outputs")
    response: str = Field(
        default="document",
        description="Response mode: 'raw' (sync) or 'document' (async)",
    )
    subscriber: dict[str, t.Any] | None = Field(
        default=None,
        description="Optional callback subscriber (successUri, etc.)",
    )

    model_config = {"extra": "allow"}

    @classmethod
    def validate_body(cls, body: dict[str, t.Any] | None) -> "ExecuteRequestValidator":
        """Validate and return parsed execute request body."""
        if body is None:
            raise AppException(
                "Request body is required",
                status_code=HttpStatusCodes.BAD_REQUEST.value,
            )
        try:
            return cls.model_validate(body)
        except Exception as e:
            raise AppException(
                f"Invalid execute request: {e!s}",
                status_code=HttpStatusCodes.BAD_REQUEST.value,
            ) from e
