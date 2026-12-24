from fastapi import APIRouter, Depends
from app.modules.users.schemas import UserRead
from app.modules.users.service import get_current_user, require_role
from .schemas import SLARead
from .service import SLAService, get_sla_service

router = APIRouter(prefix="/api/sla", tags=["SLA"])


@router.get("/ticket/{ticket_id}", response_model=SLARead)
async def get_ticket_sla(
    ticket_id: int,
    current_user: UserRead = Depends(get_current_user),
    service: SLAService = Depends(get_sla_service),
):
    return await service.get_by_ticket_id(ticket_id)


@router.post("/check-overdue", response_model=list[SLARead])
async def check_overdue(
    current_user: UserRead = Depends(require_role("agent", "admin")),
    service: SLAService = Depends(get_sla_service),
):
    return await service.check_overdue_tickets()
