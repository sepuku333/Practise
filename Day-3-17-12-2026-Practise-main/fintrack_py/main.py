from storage import MemoryStorage
from modules.validator import validate_transaction
from modules.analytics import calculate_totals, expenses_by_category
from modules.exporter import export_to_json, export_to_csv

def run():
    db = MemoryStorage()
    while True:
        print("\n=== FinTrack ===")
        print("1. Добавить операцию | 2. Список | 3. Аналитика | 4. Экспорт | 0. Выход")
        cmd = input("Выбор: ").strip()

        if cmd == "1":
            title = input("Название: ")
            try:
                amount = float(input("Сумма: "))
            except ValueError:
                print("Ошибка: сумма должна быть числом.")
                continue
            category = input("Категория: ")
            tx_type = input("Тип (income/expense): ").strip()

            is_valid, msg = validate_transaction(title, amount, category, tx_type)
            if not is_valid:
                print(msg)
                continue

            db.add(title.strip(), amount, category.strip(), tx_type)
            print("Сохранено.")

        elif cmd == "2":
            items = db.get_all()
            if not items:
                print("Список операций пуст.")
            for t in items:
                print(f"[{t.id}] {t.tx_type.upper()}: {t.title} - {t.amount:.2f} ({t.category})")

        elif cmd == "3":
            items = db.get_all()
            totals = calculate_totals(items)
            print(f"Общий доход:  {totals['income']:.2f}")
            print(f"Общий расход: {totals['expense']:.2f}")
            print(f"Баланс:       {totals['balance']:.2f}")

            by_cat = expenses_by_category(items)
            if by_cat:
                print("Расходы по категориям:")
                for cat, total in by_cat.items():
                    print(f"  - {cat}: {total:.2f}")

        elif cmd == "4":
            fmt = input("Формат (csv/json): ").strip().lower()
            filepath = input("Имя файла (например, report.csv или report.json): ").strip()
            if not filepath:
                print("Ошибка: имя файла не может быть пустым.")
                continue
            items = db.get_all()
            if fmt == "json":
                export_to_json(items, filepath)
                print(f"Экспортировано в {filepath}")
            elif fmt == "csv":
                export_to_csv(items, filepath)
                print(f"Экспортировано в {filepath}")
            else:
                print("Ошибка: поддерживаются только форматы csv и json.")

        elif cmd == "0":
            break

if __name__ == "__main__":
    run()
