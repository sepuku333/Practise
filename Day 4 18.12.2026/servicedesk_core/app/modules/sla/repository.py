from datetime import datetime
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from .models import SLARecord


class SLARepository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def create(self, ticket_id: int, deadline_at: datetime) -> SLARecord:
        record = SLARecord(ticket_id=ticket_id, deadline_at=deadline_at)
        self.db.add(record)
        await self.db.commit()
        await self.db.refresh(record)
        return record

    async def get_by_ticket_id(self, ticket_id: int) -> SLARecord | None:
        res = await self.db.execute(select(SLARecord).where(SLARecord.ticket_id == ticket_id))
        return res.scalar_one_or_none()

    async def get_unbreached_expired(self, now: datetime) -> list[SLARecord]:
        res = await self.db.execute(
            select(SLARecord).where(SLARecord.is_breached.is_(False), SLARecord.deadline_at < now)
        )
        return list(res.scalars().all())

    async def mark_breached(self, record: SLARecord) -> SLARecord:
        record.is_breached = True
        await self.db.commit()
        await self.db.refresh(record)
        return record
