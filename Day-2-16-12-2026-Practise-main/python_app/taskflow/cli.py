from .manager import TaskManager
from .analytics import AnalyticsService
from .exceptions import TaskFlowError


class CLIController:
    def __init__(self, manager: TaskManager, analytics: AnalyticsService) -> None:
        self.mgr = manager
        self.analytics = analytics

    def run(self) -> None:
        print("TaskFlow CLI v1.0. Команды: add, list, done, del, report, exit")
        while True:
            raw = input("> ").strip().split(maxsplit=1)
            if not raw:
                continue
            cmd, arg = raw[0].lower(), (raw[1] if len(raw) > 1 else "")
            try:
                if cmd == "exit":
                    break
                elif cmd == "add":
                    parts = [p.strip() for p in arg.split("|")]
                    t = self.mgr.add_task(parts[0], int(parts[1]) if len(parts) > 1 else 2)
                    print(f"[OK] Создана #{t.id}: {t.title} (P{t.priority})")
                elif cmd == "list":
                    for t in self.mgr.get_all():
                        mark = "✔" if t.is_done else " "
                        print(f"[{mark}] #{t.id} (P{t.priority}) {t.title}")
                elif cmd == "done":
                    t = self.mgr.complete_task(int(arg))
                    print(f"[OK] Выполнена #{t.id}")
                elif cmd == "del":
                    self.mgr.delete_task(int(arg))
                    print(f"[OK] Удалена #{arg}")
                elif cmd == "report":
                    print("Сводка:", self.analytics.summary(self.mgr.get_all()))
                else:
                    print("Неизвестная команда. Пример: add Купить молоко | 2")
            except (TaskFlowError, ValueError) as err:
                print(f"[Ошибка] {err}")
