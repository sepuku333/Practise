# TaskFlow CLI v1.0.0

Кросс-языковой консольный трекер задач, разработанный на **Python 3.10+** и **C++17** по принципам модульной архитектуры (SRP, DI, OCP).

## Структура модулей
- `models` — сущность задачи `Task` (`id`, `title`, `priority`, `is_done`, `tags`).
- `validator` — валидация входных данных (`ValidationError`).
- `contracts` — интерфейсы хранилища (`StorageProtocol` / `IStorage`).
- `storage` — сохранение в `JSON` (с бэкапом `.bak`) и `CSV` (`JsonStorage`, `CsvStorage`).
- `events` — шина событий (`EventBus` / `EventHook`) для логирования.
- `manager` — ядро бизнес-логики со сложностью поиска $O(1)$ (`dict` / `std::unordered_map`).
- `analytics` — независимый модуль статистики по принципу Open/Closed.
- `cli` / `main` — консольный интерфейс и точка сборки зависимостей (Composition Root).

## Запуск и тестирование

### Python
```bash
cd python_app
python main.py       # запуск приложения
pytest               # запуск автотестов
```

### C++17
```bash
cd cpp_app
cmake -B build && cmake --build build
./build/taskflow_cli # запуск приложения
```

## Команды CLI
- **Python:** `add Название | 2`, `list`, `done 1`, `del 1`, `report`, `exit`
- **C++:** `add 2 Название`, `list`, `done 1`, `del 1`, `report`, `exit`
