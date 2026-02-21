from __future__ import annotations

from datetime import datetime
from typing import Any
from uuid import uuid4

from sqlalchemy import DateTime, String, Text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.repository.base import Base


def _utc_now() -> datetime:
    from datetime import timezone
    return datetime.now(timezone.utc)


class Process(Base):
    __tablename__ = "processes"

    id: Mapped[str] = mapped_column(String(255), primary_key=True)
    title: Mapped[str] = mapped_column(String(512), nullable=False, default="")
    description: Mapped[str] = mapped_column(Text, nullable=False, default="")
    version: Mapped[str] = mapped_column(String(64), nullable=False, default="1.0.0")
    job_control_options: Mapped[str | None] = mapped_column(JSONB, nullable=True)  # list of strings
    output_transmission: Mapped[str | None] = mapped_column(JSONB, nullable=True)
    inputs_schema: Mapped[dict[str, Any] | None] = mapped_column(JSONB, nullable=True)
    outputs_schema: Mapped[dict[str, Any] | None] = mapped_column(JSONB, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utc_now)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utc_now, onupdate=_utc_now)

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "version": self.version,
            "links": [],
        }


class Job(Base):
    __tablename__ = "jobs"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    process_id: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    status: Mapped[str] = mapped_column(String(32), nullable=False, default="running")  # running, successful, failed, dismissed
    created: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utc_now)
    started: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    finished: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    updated: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    progress: Mapped[int | None] = mapped_column(nullable=True)
    message: Mapped[str | None] = mapped_column(Text, nullable=True)
    inputs: Mapped[dict[str, Any] | None] = mapped_column(JSONB, nullable=True)
    requested_outputs: Mapped[list[str] | None] = mapped_column(JSONB, nullable=True)  # list of output names
    result_outputs: Mapped[dict[str, Any] | None] = mapped_column(JSONB, nullable=True)

    def to_status_dict(self, base_url: str = "") -> dict[str, Any]:
        prefix = base_url.rstrip("/") if base_url else ""
        links = [
            {"rel": "self", "type": "application/json", "href": f"{prefix}/jobs/{self.id}"},
            {"rel": "results", "type": "application/json", "href": f"{prefix}/jobs/{self.id}/results"},
        ]
        out = {"jobID": self.id, "status": self.status, "links": links}
        out["processID"] = self.process_id
        out["created"] = self.created.isoformat().replace("+00:00", "Z") if self.created else None
        if self.started:
            out["started"] = self.started.isoformat().replace("+00:00", "Z")
        if self.finished:
            out["finished"] = self.finished.isoformat().replace("+00:00", "Z")
        if self.updated:
            out["updated"] = self.updated.isoformat().replace("+00:00", "Z")
        if self.progress is not None:
            out["progress"] = self.progress
        if self.message:
            out["message"] = self.message
        return out
