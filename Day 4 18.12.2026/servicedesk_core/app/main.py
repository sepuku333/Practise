import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI

from app.core.config import settings
from app.core.database import Base, engine
from app.core.events import SLABreachedEvent, TicketCreatedEvent, TicketStatusChangedEvent, event_bus
from app.core.exceptions import register_exception_handlers

from app.modules.users import models as _user_models  # noqa: F401
from app.modules.tickets import models as _ticket_models  # noqa: F401
from app.modules.sla import models as _sla_models  # noqa: F401
from app.modules.notifications import models as _notification_models  # noqa: F401

from app.modules.users.router import router as users_router
from app.modules.tickets.router import router as tickets_router
from app.modules.sla.router import router as sla_router
from app.modules.notifications.router import router as notifications_router

from app.modules.sla.service import handle_ticket_created
from app.modules.notifications.service import handle_sla_breached, handle_ticket_status_changed

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")


@asynccontextmanager
async def lifespan(app: FastAPI):
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    event_bus.subscribe(TicketCreatedEvent, handle_ticket_created)
    event_bus.subscribe(TicketStatusChangedEvent, handle_ticket_status_changed)
    event_bus.subscribe(SLABreachedEvent, handle_sla_breached)
    yield


app = FastAPI(title=settings.APP_NAME, version="1.0.0", lifespan=lifespan)
register_exception_handlers(app)

app.include_router(users_router)
app.include_router(tickets_router)
app.include_router(sla_router)
app.include_router(notifications_router)
