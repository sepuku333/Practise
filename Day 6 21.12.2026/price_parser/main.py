import logging
from src.extractor import HtmlExtractor
from src.fetcher import HttpFetcher
from src.normalizer import DataNormalizer
from src.notifier import AlertNotifier
from src.repository import PriceRepository
from src.scheduler import PriceMonitorService


def setup_logging() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )


def print_menu() -> None:
    print("\n" + "=" * 50)
    print("   ПАРСЕР ЦЕН С МАРКЕТПЛЕЙСОВ И САЙТОВ ОБЪЯВЛЕНИЙ")
    print("=" * 50)
    print("1. Показать список отслеживаемых товаров")
    print("2. Добавить новый товар (URL)")
    print("3. Удалить товар из списка")
    print("4. Запустить проверку цен прямо сейчас (разово)")
    print("5. Запустить автоматический мониторинг по расписанию")
    print("6. Выгрузить историю цен в CSV (для Excel)")
    print("7. Добавить 2 тестовые книги (books.toscrape)")
    print("0. Выход")
    print("-" * 50)


def main() -> None:
    setup_logging()

    repository = PriceRepository(db_path="data/prices.db")
    fetcher = HttpFetcher(timeout=10, max_retries=3, delay_range=(1.5, 3.0))
    extractor = HtmlExtractor()
    normalizer = DataNormalizer()
    notifier = AlertNotifier(alert_log_path="data/alerts.log")

    monitor = PriceMonitorService(
        repository=repository,
        fetcher=fetcher,
        extractor=extractor,
        normalizer=normalizer,
        notifier=notifier,
    )

    while True:
        print_menu()
        choice = input("Выберите действие: ").strip()

        if choice == "1":
            items = repository.get_active_items()
            if not items:
                print("\nСписок пуст.")
            else:
                print("\nОтслеживаемые товары:")
                for item in items:
                    last_price = repository.get_last_price(item.id)
                    last_str = f"{last_price:.2f}" if last_price is not None else "еще не проверялась"
                    target_str = f"{item.target_price:.2f}" if item.target_price is not None else "не задана"
                    print(
                        f"  [ID: {item.id}] {item.title}\n"
                        f"      URL: {item.url}\n"
                        f"      Последняя цена: {last_str} | Целевая цена: {target_str}"
                    )

        elif choice == "2":
            url = input("Введите URL страницы товара: ").strip()
            if not url:
                print("[Ошибка] URL не может быть пустым.")
                continue

            title = input("Введите название (или нажмите Enter, чтобы взять с сайта): ").strip()
            if not title:
                title = "Новый товар"

            target_raw = input("Введите желаемую (целевую) цену (или Enter, чтобы пропустить): ").strip()
            target_price = None
            if target_raw:
                try:
                    target_price = float(target_raw.replace(",", "."))
                except ValueError:
                    print("[Предупреждение] Некорректная цена, порог не установлен.")

            item_id = repository.add_item(url=url, title=title, target_price=target_price)
            if item_id:
                print(f"[ОК] Товар успешно добавлен с ID = {item_id}.")
            else:
                print("[Ошибка] Этот URL уже есть в базе данных.")

        elif choice == "3":
            raw_id = input("Введите ID товара для удаления: ").strip()
            if raw_id.isdigit() and repository.remove_item(int(raw_id)):
                print("[ОК] Товар и его история цен удалены.")
            else:
                print("[Ошибка] Товар с таким ID не найден.")

        elif choice == "4":
            monitor.check_all_items()

        elif choice == "5":
            raw_min = input("Введите интервал проверки в минутах (по умолчанию 30): ").strip()
            minutes = int(raw_min) if raw_min.isdigit() and int(raw_min) > 0 else 30
            monitor.run_periodically(interval_minutes=minutes)

        elif choice == "6":
            raw_id = input("Введите ID товара для выгрузки (или Enter для выгрузки всех): ").strip()
            item_id = int(raw_id) if raw_id.isdigit() else None
            count = repository.export_to_csv(output_path="data/export.csv", item_id=item_id)
            print(f"[ОК] Выгружено записей: {count}. Файл сохранен: data/export.csv")

        elif choice == "7":
            base_host = "".join(["https://", "books", ".", "toscrape", ".", "com"])
            demo_urls = [
                (
                    base_host + "/catalogue/a-light-in-the-attic_1000/index.html",
                    "A Light in the Attic",
                    55.00,
                ),
                (
                    base_host + "/catalogue/tipping-the-velvet_999/index.html",
                    "Tipping the Velvet",
                    50.00,
                ),
            ]
            added = 0
            for url, title, target in demo_urls:
                if repository.add_item(url=url, title=title, target_price=target):
                    added += 1
            print(f"[ОК] Добавлено тестовых товаров: {added}.")


        elif choice == "0":
            print("Выход из программы.")
            break

        else:
            print("[Ошибка] Неизвестная команда, выберите пункт из меню.")


if __name__ == "__main__":
    main()
