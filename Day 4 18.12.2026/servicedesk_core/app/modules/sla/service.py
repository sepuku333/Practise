from datetime import datetime, timedelta, timezone
from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import AsyncSessionLocal, get_db
from app.core.events import EventBus, SLABreachedEvent, TicketCreatedEvent, event_bus
from app.core.exceptions import NotFoundError
from .repository import SLARepository
from .schemas import SLARead

PRIORITY_HOURS = {
    "high": 2,
    "medium": 8,
    "low": 24,
}


class SLAService:
    def __init__(self, repo: SLARepository, bus: EventBus) -> None:
        self.repo = repo
        self.bus = bus

    async def create_for_ticket(self, ticket_id: int, priority: str, created_at: datetime) -> SLARead:
        hours = PRIORITY_HOURS.get(priority, 8)
        deadline = created_at + timedelta(hours=hours)
        record = await self.repo.create(ticket_id=ticket_id, deadline_at=deadline)
        return SLARead.model_validate(record)

    async def get_by_ticket_id(self, ticket_id: int) -> SLARead:
        record = await self.repo.get_by_ticket_id(ticket_id)
        if not record:
            raise NotFoundError(f"Запись SLA для заявки id={ticket_id} не найдена")
        return SLARead.model_validate(record)

    async def check_overdue_tickets(self, now: datetime | None = None) -> list[SLARead]:
        current_time = now or datetime.now(timezone.utc)
        expired = await self.repo.get_unbreached_expired(current_time)
        breached_list: list[SLARead] = []
        for record in expired:
            updated = await self.repo.mark_breached(record)
            await self.bus.publish(
                SLABreachedEvent(
                    ticket_id=updated.ticket_id,
                    sla_id=updated.id,
                    deadline_at=updated.deadline_at,
                )
            )
            breached_list.append(SLARead.model_validate(updated))
        return breached_list


async def handle_ticket_created(event: TicketCreatedEvent) -> None:
    async with AsyncSessionLocal() as session:
        service = SLAService(SLARepository(session), event_bus)
        await service.create_for_ticket(event.ticket_id, event.priority, event.created_at)


async def get_sla_service(db: AsyncSession = Depends(get_db)) -> SLAService:
    return SLAService(SLARepository(db), event_bus)
