# Отчет о тестировании TaskFlow CLI

## 1. Python (`pytest`)
- **Команда запуска:** `pytest -v` (из директории `python_app/`)
- **Покрытие:** валидация пустых/коротких заголовков и неверных приоритетов (`ValidationError`), несуществующие ID (`TaskNotFoundError`), полный цикл CRUD и расчет аналитики (`AnalyticsService`).
- **Статус:** PASSED (все тесты пройдены, код возврата `0`).

## 2. C++17 (`test_runner`)
- **Команда сборки и запуска:** `g++ -std=c++17 -Wall -Wextra -Iinclude tests/test_runner.cpp src/validator.cpp src/storage.cpp src/manager.cpp src/analytics.cpp -o test_runner && ./test_runner`
- **Покрытие:** изоляция через `MockStorage`, выброс `TaskNotFoundError`, проверка деления на ноль в `build_summary` на пустом списке и полный цикл CRUD.
- **Статус:** `Все C++ тесты пройдены успешно!` (код возврата `0`).
