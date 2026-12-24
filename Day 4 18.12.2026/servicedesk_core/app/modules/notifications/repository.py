from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from .models import NotificationLog


class NotificationRepository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def create(self, recipient_id: int, message: str, channel: str = "console") -> NotificationLog:
        log = NotificationLog(recipient_id=recipient_id, message=message, channel=channel)
        self.db.add(log)
        await self.db.commit()
        await self.db.refresh(log)
        return log

    async def list_all(self) -> list[NotificationLog]:
        res = await self.db.execute(select(NotificationLog).order_by(NotificationLog.id.desc()))
        return list(res.scalars().all())
