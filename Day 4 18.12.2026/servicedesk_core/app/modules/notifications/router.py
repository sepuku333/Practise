from fastapi import APIRouter, Depends
from app.modules.users.schemas import UserRead
from app.modules.users.service import require_role
from .schemas import NotificationRead
from .service import NotificationService, get_notification_service

router = APIRouter(prefix="/api/notifications", tags=["Notifications"])


@router.get("", response_model=list[NotificationRead])
async def list_notifications(
    current_user: UserRead = Depends(require_role("agent", "admin")),
    service: NotificationService = Depends(get_notification_service),
):
    return await service.list_notifications()
