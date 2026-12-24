import json
import shutil
from pathlib import Path
from dataclasses import asdict
from typing import List
from .models import Task
from .exceptions import StorageError


class JsonStorage:
    def __init__(self, filepath: str) -> None:
        self.path = Path(filepath)

    def load_all(self) -> List[Task]:
        if not self.path.exists():
            return []
        try:
            raw = json.loads(self.path.read_text(encoding="utf-8"))
            return [Task(**item) for item in raw]
        except (OSError, json.JSONDecodeError, TypeError) as err:
            raise StorageError(f"Файл данных поврежден: {err}") from err

    def save_all(self, tasks: List[Task]) -> bool:
        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            if self.path.exists():
                shutil.copy2(self.path, self.path.with_suffix(".bak"))
            payload = [asdict(t) for t in tasks]
            self.path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
            return True
        except OSError as err:
            raise StorageError(f"Ошибка сохранения: {err}") from err
