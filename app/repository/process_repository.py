from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.repository.models import Process


class ProcessRepository:
    async def get_all(self, session: AsyncSession) -> list[Process]:

        result = await session.execute(select(Process).order_by(Process.id))
        return list(result.scalars().all())

    async def get_by_id(self, session: AsyncSession, process_id: str) -> Process | None:
        result = await session.execute(select(Process).where(Process.id == process_id))
        return result.scalar_one_or_none()

    async def exists(self, session: AsyncSession, process_id: str) -> bool:
        p = await self.get_by_id(session, process_id)
        return p is not None

    async def create(
        self,
        session: AsyncSession,
        *,
        id: str,
        title: str = "",
        description: str = "",
        version: str = "1.0.0",
        job_control_options: list[str] | None = None,
        output_transmission: list[str] | None = None,
        inputs_schema: dict | None = None,
        outputs_schema: dict | None = None,
    ) -> Process:
        process = Process(
            id=id,
            title=title,
            description=description,
            version=version,
            job_control_options=job_control_options,
            output_transmission=output_transmission,
            inputs_schema=inputs_schema,
            outputs_schema=outputs_schema,
        )
        session.add(process)
        await session.flush()
        return process

    async def count(self, session: AsyncSession) -> int:
        from sqlalchemy import func
        result = await session.execute(select(func.count()).select_from(Process))
        return result.scalar() or 0


process_repository = ProcessRepository()
