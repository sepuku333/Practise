import logging
from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import AsyncSessionLocal, get_db
from app.core.events import SLABreachedEvent, TicketStatusChangedEvent
from .repository import NotificationRepository
from .schemas import NotificationRead

logger = logging.getLogger("servicedesk.notifications")


class NotificationService:
    def __init__(self, repo: NotificationRepository) -> None:
        self.repo = repo

    async def send_notification(self, recipient_id: int, message: str, channel: str = "console") -> NotificationRead:
        log = await self.repo.create(recipient_id=recipient_id, message=message, channel=channel)
        logger.info("[NOTIFICATION -> user=%s via %s]: %s", recipient_id, channel, message)
        return NotificationRead.model_validate(log)

    async def list_notifications(self) -> list[NotificationRead]:
        logs = await self.repo.list_all()
        return [NotificationRead.model_validate(item) for item in logs]


async def handle_ticket_status_changed(event: TicketStatusChangedEvent) -> None:
    async with AsyncSessionLocal() as session:
        service = NotificationService(NotificationRepository(session))
        msg = f"Статус заявки #{event.ticket_id} изменён с '{event.old_status}' на '{event.new_status}'."
        await service.send_notification(recipient_id=event.author_id, message=msg, channel="email")


async def handle_sla_breached(event: SLABreachedEvent) -> None:
    async with AsyncSessionLocal() as session:
        service = NotificationService(NotificationRepository(session))
        msg = f"ВНИМАНИЕ! Нарушен срок SLA (#{event.sla_id}) по заявке #{event.ticket_id}."
        await service.send_notification(recipient_id=0, message=msg, channel="console")


async def get_notification_service(db: AsyncSession = Depends(get_db)) -> NotificationService:
    return NotificationService(NotificationRepository(db))
