import os
from datetime import datetime
from taskflow.storage import JsonStorage
from taskflow.events import EventBus
from taskflow.manager import TaskManager
from taskflow.analytics import AnalyticsService
from taskflow.cli import CLIController


def log_event(event_name: str):
    def _handler(task):
        with open("logs/taskflow.log", "a", encoding="utf-8") as f:
            f.write(f"{datetime.now().isoformat()} [{event_name}] #{task.id} {task.title}\n")
    return _handler


if __name__ == "__main__":
    os.makedirs("logs", exist_ok=True)
    bus = EventBus()
    bus.subscribe("task_added", log_event("ADDED"))
    bus.subscribe("task_completed", log_event("DONE"))
    storage = JsonStorage("data/tasks.json")
    manager = TaskManager(storage=storage, bus=bus)
    cli = CLIController(manager=manager, analytics=AnalyticsService())
    cli.run()
