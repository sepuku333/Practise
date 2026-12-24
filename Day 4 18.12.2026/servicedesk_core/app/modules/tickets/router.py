from typing import Literal
from fastapi import APIRouter, Depends, Query
from app.modules.users.schemas import UserRead
from app.modules.users.service import get_current_user, require_role
from .schemas import CommentCreate, CommentRead, TicketAssign, TicketCreate, TicketRead, TicketStatusUpdate
from .service import TicketService, get_ticket_service

router = APIRouter(prefix="/api/tickets", tags=["Tickets"])


@router.post("", response_model=TicketRead, status_code=201)
async def create_ticket(
    data: TicketCreate,
    current_user: UserRead = Depends(require_role("client")),
    service: TicketService = Depends(get_ticket_service),
):
    return await service.create_ticket(data, current_user.id)


@router.get("", response_model=list[TicketRead])
async def list_tickets(
    status: Literal["new", "in_progress", "resolved", "closed"] | None = None,
    priority: Literal["low", "medium", "high"] | None = None,
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    current_user: UserRead = Depends(get_current_user),
    service: TicketService = Depends(get_ticket_service),
):
    return await service.list_tickets(status=status, priority=priority, limit=limit, offset=offset)


@router.get("/{ticket_id}", response_model=TicketRead)
async def get_ticket(
    ticket_id: int,
    current_user: UserRead = Depends(get_current_user),
    service: TicketService = Depends(get_ticket_service),
):
    return await service.get_ticket(ticket_id)


@router.patch("/{ticket_id}/assign", response_model=TicketRead)
async def assign_ticket(
    ticket_id: int,
    data: TicketAssign,
    current_user: UserRead = Depends(require_role("agent", "admin")),
    service: TicketService = Depends(get_ticket_service),
):
    return await service.assign_agent(ticket_id, data.assignee_id)


@router.patch("/{ticket_id}/status", response_model=TicketRead)
async def update_ticket_status(
    ticket_id: int,
    data: TicketStatusUpdate,
    current_user: UserRead = Depends(require_role("agent", "admin")),
    service: TicketService = Depends(get_ticket_service),
):
    return await service.change_status(ticket_id, data.status)


@router.post("/{ticket_id}/comments", response_model=CommentRead, status_code=201)
async def create_comment(
    ticket_id: int,
    data: CommentCreate,
    current_user: UserRead = Depends(get_current_user),
    service: TicketService = Depends(get_ticket_service),
):
    return await service.add_comment(ticket_id, current_user.id, data)


@router.get("/{ticket_id}/comments", response_model=list[CommentRead])
async def list_comments(
    ticket_id: int,
    current_user: UserRead = Depends(get_current_user),
    service: TicketService = Depends(get_ticket_service),
):
    return await service.get_comments(ticket_id)
