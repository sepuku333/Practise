from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.events import EventBus, TicketCreatedEvent, TicketStatusChangedEvent, event_bus
from app.core.exceptions import ForbiddenError, NotFoundError
from app.modules.users.service import UserService, get_user_service
from .repository import TicketRepository
from .schemas import CommentCreate, CommentRead, TicketCreate, TicketRead


class TicketService:
    def __init__(self, repo: TicketRepository, user_service: UserService, bus: EventBus) -> None:
        self.repo = repo
        self.user_service = user_service
        self.bus = bus

    async def create_ticket(self, data: TicketCreate, author_id: int) -> TicketRead:
        ticket = await self.repo.create(data.title, data.description, data.priority, author_id)
        await self.bus.publish(
            TicketCreatedEvent(
                ticket_id=ticket.id,
                author_id=ticket.author_id,
                priority=ticket.priority,
                created_at=ticket.created_at,
            )
        )
        return TicketRead.model_validate(ticket)

    async def list_tickets(
        self, status: str | None = None, priority: str | None = None, limit: int = 20, offset: int = 0
    ) -> list[TicketRead]:
        tickets = await self.repo.list_tickets(status=status, priority=priority, limit=limit, offset=offset)
        return [TicketRead.model_validate(t) for t in tickets]

    async def get_ticket(self, ticket_id: int) -> TicketRead:
        ticket = await self.repo.get_by_id(ticket_id)
        if not ticket:
            raise NotFoundError(f"Заявка id={ticket_id} не найдена")
        return TicketRead.model_validate(ticket)

    async def assign_agent(self, ticket_id: int, assignee_id: int) -> TicketRead:
        ticket = await self.repo.get_by_id(ticket_id)
        if not ticket:
            raise NotFoundError(f"Заявка id={ticket_id} не найдена")
        assignee = await self.user_service.get_user_by_id(assignee_id)
        if assignee.role not in ("agent", "admin"):
            raise ForbiddenError("Назначить можно только пользователя с ролью agent или admin")
        old_status = ticket.status
        ticket.assignee_id = assignee_id
        if ticket.status == "new":
            ticket.status = "in_progress"
        updated = await self.repo.save(ticket)
        if old_status != updated.status:
            await self.bus.publish(
                TicketStatusChangedEvent(
                    ticket_id=updated.id, author_id=updated.author_id, old_status=old_status, new_status=updated.status
                )
            )
        return TicketRead.model_validate(updated)

    async def change_status(self, ticket_id: int, new_status: str) -> TicketRead:
        ticket = await self.repo.get_by_id(ticket_id)
        if not ticket:
            raise NotFoundError(f"Заявка id={ticket_id} не найдена")
        old_status = ticket.status
        ticket.status = new_status
        updated = await self.repo.save(ticket)
        if old_status != new_status:
            await self.bus.publish(
                TicketStatusChangedEvent(
                    ticket_id=updated.id, author_id=updated.author_id, old_status=old_status, new_status=new_status
                )
            )
        return TicketRead.model_validate(updated)

    async def add_comment(self, ticket_id: int, author_id: int, data: CommentCreate) -> CommentRead:
        ticket = await self.repo.get_by_id(ticket_id)
        if not ticket:
            raise NotFoundError(f"Заявка id={ticket_id} не найдена")
        comment = await self.repo.add_comment(ticket_id, author_id, data.text)
        return CommentRead.model_validate(comment)

    async def get_comments(self, ticket_id: int) -> list[CommentRead]:
        ticket = await self.repo.get_by_id(ticket_id)
        if not ticket:
            raise NotFoundError(f"Заявка id={ticket_id} не найдена")
        comments = await self.repo.list_comments(ticket_id)
        return [CommentRead.model_validate(c) for c in comments]


async def get_ticket_service(
    db: AsyncSession = Depends(get_db),
    user_service: UserService = Depends(get_user_service),
) -> TicketService:
    return TicketService(TicketRepository(db), user_service, event_bus)
