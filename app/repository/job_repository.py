from __future__ import annotations

from datetime import datetime, timezone
from uuid import uuid4

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.repository.models import Job


def _utc_now() -> datetime:
    return datetime.now(tz=timezone.utc)


class JobRepository:

    async def get_all(self, session: AsyncSession) -> list[Job]:
        result = await session.execute(select(Job).order_by(Job.created.desc()))
        return list(result.scalars().all())

    async def get_by_id(self, session: AsyncSession, job_id: str) -> Job | None:
        result = await session.execute(select(Job).where(Job.id == job_id))
        return result.scalar_one_or_none()

    async def create(
        self,
        session: AsyncSession,
        *,
        process_id: str,
        inputs: dict | None = None,
        requested_outputs: list[str] | None = None,
    ) -> Job:
        now = _utc_now()
        job_id = str(uuid4())
        job = Job(
            id=job_id,
            process_id=process_id,
            status="running",
            created=now,
            started=now,
            finished=None,
            updated=now,
            inputs=inputs,
            requested_outputs=requested_outputs,
            result_outputs=None,
        )
        session.add(job)
        await session.flush()
        return job

    async def set_result(
        self,
        session: AsyncSession,
        job_id: str,
        result_outputs: dict,
    ) -> Job | None:
        job = await self.get_by_id(session, job_id)
        if job is None:
            return None
        job.status = "successful"
        job.result_outputs = result_outputs
        job.finished = _utc_now()
        job.updated = job.finished
        await session.flush()
        return job

    async def set_dismissed(self, session: AsyncSession, job_id: str) -> Job | None:
        job = await self.get_by_id(session, job_id)
        if job is None:
            return None
        job.status = "dismissed"
        job.updated = _utc_now()
        await session.flush()
        return job


job_repository = JobRepository()
