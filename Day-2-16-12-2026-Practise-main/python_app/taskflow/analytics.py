from collections import Counter
from typing import List
from .models import Task


class AnalyticsService:
    def summary(self, tasks: List[Task]) -> dict:
        total = len(tasks)
        done = sum(1 for t in tasks if t.is_done)
        rate = round(done / total * 100, 1) if total else 0.0
        return {
            "total": total,
            "done": done,
            "rate": rate,
            "priorities": dict(Counter(t.priority for t in tasks))
        }
