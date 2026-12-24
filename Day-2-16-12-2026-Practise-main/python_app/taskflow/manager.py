from typing import Dict, List, Optional
from .models import Task
from .contracts import StorageProtocol
from .validator import validate_task
from .events import EventBus
from .exceptions import TaskNotFoundError


class TaskManager:
    def __init__(self, storage: StorageProtocol, bus: EventBus) -> None:
        self._storage = storage
        self._bus = bus
        loaded = self._storage.load_all()
        self._tasks: Dict[int, Task] = {t.id: t for t in loaded}
        self._next_id = max(self._tasks.keys(), default=0) + 1

    def add_task(self, title: str, priority: int, tags: Optional[List[str]] = None) -> Task:
        clean_title = validate_task(title, priority)
        task = Task(id=self._next_id, title=clean_title, priority=priority, tags=tags or [])
        self._tasks[task.id] = task
        self._next_id += 1
        self._storage.save_all(self.get_all())
        self._bus.emit("task_added", task)
        return task

    def complete_task(self, task_id: int) -> Task:
        if task_id not in self._tasks:
            raise TaskNotFoundError(f"Задача #{task_id} не найдена")
        self._tasks[task_id].is_done = True
        self._storage.save_all(self.get_all())
        self._bus.emit("task_completed", self._tasks[task_id])
        return self._tasks[task_id]

    def delete_task(self, task_id: int) -> None:
        if task_id not in self._tasks:
            raise TaskNotFoundError(f"Задача #{task_id} не найдена")
        removed = self._tasks.pop(task_id)
        self._storage.save_all(self.get_all())
        self._bus.emit("task_deleted", removed)

    def get_all(self) -> List[Task]:
        return list(self._tasks.values())
