from collections import defaultdict
from collections.abc import Awaitable, Callable
from dataclasses import dataclass
from datetime import datetime
from typing import Any


@dataclass
class DomainEvent:
    pass


@dataclass
class TicketCreatedEvent(DomainEvent):
    ticket_id: int
    author_id: int
    priority: str
    created_at: datetime


@dataclass
class TicketStatusChangedEvent(DomainEvent):
    ticket_id: int
    author_id: int
    old_status: str
    new_status: str


@dataclass
class SLABreachedEvent(DomainEvent):
    ticket_id: int
    sla_id: int
    deadline_at: datetime


EventHandler = Callable[[Any], Awaitable[None]]


class EventBus:
    def __init__(self) -> None:
        self._subscribers: dict[type[DomainEvent], list[EventHandler]] = defaultdict(list)

    def subscribe(self, event_type: type[DomainEvent], handler: EventHandler) -> None:
        self._subscribers[event_type].append(handler)

    async def publish(self, event: DomainEvent) -> None:
        for handler in self._subscribers[type(event)]:
            await handler(event)


event_bus = EventBus()
