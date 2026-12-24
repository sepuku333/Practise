from datetime import datetime, timedelta, timezone
from unittest.mock import AsyncMock
import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.pool import StaticPool

import app.core.database as db_module
from app.core.database import Base, get_db
from app.core.events import EventBus, SLABreachedEvent
from app.main import app
from app.modules.notifications.service import NotificationService
from app.modules.sla.service import SLAService
from app.modules.tickets.schemas import TicketCreate
from app.modules.tickets.service import TicketService
from app.modules.users.schemas import UserCreate
from app.modules.users.service import UserService

TEST_DB_URL = "sqlite+aiosqlite://"


@pytest_asyncio.fixture
async def setup_test_db(monkeypatch):
    test_engine = create_async_engine(
        TEST_DB_URL, connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    TestSessionLocal = async_sessionmaker(bind=test_engine, class_=AsyncSession, expire_on_commit=False)

    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    monkeypatch.setattr(db_module, "AsyncSessionLocal", TestSessionLocal)
    import app.modules.sla.service as sla_srv_mod
    import app.modules.notifications.service as notif_srv_mod

    monkeypatch.setattr(sla_srv_mod, "AsyncSessionLocal", TestSessionLocal)
    monkeypatch.setattr(notif_srv_mod, "AsyncSessionLocal", TestSessionLocal)

    async def override_get_db():
        async with TestSessionLocal() as session:
            yield session

    app.dependency_overrides[get_db] = override_get_db
    yield
    app.dependency_overrides.clear()
    await test_engine.dispose()


# --- Unit-тесты сервисов с mock-зависимостями ---
@pytest.mark.asyncio
async def test_unit_user_service_register():
    mock_repo = AsyncMock()
    mock_repo.get_by_email.return_value = None
    mock_repo.create.return_value = type(
        "UserObj", (), {"id": 1, "email": "u@test.com", "full_name": "Ivan", "role": "client", "is_active": True}
    )()
    service = UserService(mock_repo)
    res = await service.register(UserCreate(email="u@test.com", password="secret", full_name="Ivan"))
    assert res.email == "u@test.com"
    mock_repo.create.assert_awaited_once()


@pytest.mark.asyncio
async def test_unit_ticket_service_publishes_event():
    mock_repo = AsyncMock()
    now = datetime.now(timezone.utc)
    mock_repo.create.return_value = type(
        "TicketObj",
        (),
        {
            "id": 10, "title": "Не работает VPN", "description": "", "priority": "high",
            "status": "new", "author_id": 1, "assignee_id": None, "created_at": now,
        },
    )()
    mock_user_service = AsyncMock()
    bus = EventBus()
    captured = []

    async def spy(event):
        captured.append(event)

    from app.core.events import TicketCreatedEvent
    bus.subscribe(TicketCreatedEvent, spy)

    service = TicketService(mock_repo, mock_user_service, bus)
    await service.create_ticket(TicketCreate(title="Не работает VPN", priority="high"), author_id=1)
    assert len(captured) == 1
    assert captured[0].ticket_id == 10


@pytest.mark.asyncio
async def test_unit_sla_service_deadline_and_breach():
    mock_repo = AsyncMock()
    now = datetime(2026, 12, 18, 10, 0, tzinfo=timezone.utc)
    mock_repo.create.return_value = type(
        "SLAObj", (), {"id": 1, "ticket_id": 5, "deadline_at": now + timedelta(hours=2), "is_breached": False}
    )()
    bus = EventBus()
    sla_service = SLAService(mock_repo, bus)
    created = await sla_service.create_for_ticket(ticket_id=5, priority="high", created_at=now)
    assert created.deadline_at == now + timedelta(hours=2)

    expired_rec = type("SLAObj", (), {"id": 1, "ticket_id": 5, "deadline_at": now, "is_breached": False})()
    mock_repo.get_unbreached_expired.return_value = [expired_rec]
    mock_repo.mark_breached.return_value = type(
        "SLAObj", (), {"id": 1, "ticket_id": 5, "deadline_at": now, "is_breached": True}
    )()
    breached_events = []
    bus.subscribe(SLABreachedEvent, lambda e: breached_events.append(e) or AsyncMock()())
    res = await sla_service.check_overdue_tickets(now=now + timedelta(hours=3))
    assert len(res) == 1
    assert res[0].is_breached is True


@pytest.mark.asyncio
async def test_unit_notification_service():
    mock_repo = AsyncMock()
    now = datetime.now(timezone.utc)
    mock_repo.create.return_value = type(
        "LogObj", (), {"id": 1, "recipient_id": 2, "message": "Test", "channel": "console", "sent_at": now}
    )()
    service = NotificationService(mock_repo)
    res = await service.send_notification(recipient_id=2, message="Test")
    assert res.message == "Test"


# --- Сквозной сценарий (Definition of Done) ---
@pytest.mark.asyncio
async def test_e2e_servicedesk_workflow(setup_test_db):
    from app.core.events import TicketCreatedEvent, TicketStatusChangedEvent, event_bus
    from app.modules.sla.service import handle_ticket_created
    from app.modules.notifications.service import handle_sla_breached, handle_ticket_status_changed

    event_bus._subscribers.clear()
    event_bus.subscribe(TicketCreatedEvent, handle_ticket_created)
    event_bus.subscribe(TicketStatusChangedEvent, handle_ticket_status_changed)
    event_bus.subscribe(SLABreachedEvent, handle_sla_breached)

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        # 1. Регистрация клиента и агента
        r_client = await client.post(
            "/api/users/register",
            json={"email": "client@example.com", "password": "pass", "full_name": "Иван Клиент", "role": "client"},
        )
        assert r_client.status_code == 201

        r_agent = await client.post(
            "/api/users/register",
            json={"email": "agent@example.com", "password": "pass", "full_name": "Анна Агент", "role": "agent"},
        )
        assert r_agent.status_code == 201
        agent_id = r_agent.json()["id"]

        # 2. Логин клиента и создание заявки high
        tok_client = (
            await client.post("/api/users/login", data={"username": "client@example.com", "password": "pass"})
        ).json()["access_token"]
        headers_client = {"Authorization": f"Bearer {tok_client}"}

        r_ticket = await client.post(
            "/api/tickets",
            json={"title": "Упал сервер 1С", "description": "Срочно починить", "priority": "high"},
            headers=headers_client,
        )
        assert r_ticket.status_code == 201
        ticket = r_ticket.json()

        # 3. Проверка автоматического SLA (+2 часа для high)
        r_sla = await client.get(f"/api/sla/ticket/{ticket['id']}", headers=headers_client)
        assert r_sla.status_code == 200
        created_dt = datetime.fromisoformat(ticket["created_at"])
        deadline_dt = datetime.fromisoformat(r_sla.json()["deadline_at"])
        assert round((deadline_dt - created_dt).total_seconds()) == 7200

        # 4. Назначение агента -> смена статуса -> фиксация уведомления в логе
        tok_agent = (
            await client.post("/api/users/login", data={"username": "agent@example.com", "password": "pass"})
        ).json()["access_token"]
        headers_agent = {"Authorization": f"Bearer {tok_agent}"}

        r_assign = await client.patch(
            f"/api/tickets/{ticket['id']}/assign", json={"assignee_id": agent_id}, headers=headers_agent
        )
        assert r_assign.status_code == 200
        assert r_assign.json()["status"] == "in_progress"

        r_notifs = await client.get("/api/notifications", headers=headers_agent)
        assert r_notifs.status_code == 200
        assert len(r_notifs.json()) >= 1
        assert "in_progress" in r_notifs.json()[0]["message"]
