from dataclasses import dataclass, field
from typing import List


@dataclass
class Task:
    id: int
    title: str
    priority: int
    is_done: bool = False
    tags: List[str] = field(default_factory=list)
