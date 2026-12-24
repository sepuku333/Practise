from typing import List, Protocol
from .models import Task


class StorageProtocol(Protocol):
    def save_all(self, tasks: List[Task]) -> bool: ...
    def load_all(self) -> List[Task]: ...
