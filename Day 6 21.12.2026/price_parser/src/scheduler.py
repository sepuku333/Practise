import logging
import time
import schedule
from src.extractor import HtmlExtractor
from src.fetcher import HttpFetcher
from src.normalizer import DataNormalizer
from src.notifier import AlertNotifier
from src.repository import PriceRepository

logger = logging.getLogger(__name__)


class PriceMonitorService:
    """Сервис-оркестратор: объединяет модули и запускает сбор цен по расписанию."""

    def __init__(
        self,
        repository: PriceRepository,
        fetcher: HttpFetcher,
        extractor: HtmlExtractor,
        normalizer: DataNormalizer,
        notifier: AlertNotifier,
    ):
        self.repository = repository
        self.fetcher = fetcher
        self.extractor = extractor
        self.normalizer = normalizer
        self.notifier = notifier

    def check_all_items(self) -> None:
        """Выполняет один полный цикл обхода всех активных товаров."""
        items = self.repository.get_active_items()
        if not items:
            print("[Инфо] Список отслеживания пуст. Сначала добавьте хотя бы один URL.")
            return

        print(f"\n--- Запуск проверки цен (товаров в списке: {len(items)}) ---")
        for item in items:
            print(f"Проверяю: {item.title} ({item.url})")

            html = self.fetcher.fetch(item.url)
            if html is None:
                print(f"  [!] Не удалось загрузить страницу, пропускаю товар.")
                continue

            raw_data = self.extractor.extract(html)
            product = self.normalizer.normalize(raw_data)

            # Если при добавлении название было задано по умолчанию, обновляем его из карточки
            if item.title == "Новый товар" and product.title != "Неизвестный товар":
                self.repository.update_item_title(item.id, product.title)
                item.title = product.title

            old_price = self.repository.get_last_price(item.id)
            self.repository.save_price_record(
                item_id=item.id,
                price=product.price,
                in_stock=product.in_stock,
            )

            price_display = f"{product.price:.2f}" if product.price is not None else "Нет цены"
            stock_display = "В наличии" if product.in_stock else "Нет в наличии"
            print(f"  -> {product.title} | Цена: {price_display} | Статус: {stock_display}")

            self.notifier.check_and_notify(
                item=item,
                new_price=product.price,
                old_price=old_price,
            )

        print("--- Цикл проверки завершен ---\n")

    def run_periodically(self, interval_minutes: int = 30) -> None:
        """Запускает бесконечный цикл проверки цен по расписанию."""
        schedule.clear()
        schedule.every(interval_minutes).minutes.do(self.check_all_items)

        print(f"\n[Планировщик] Запущен мониторинг с интервалом каждые {interval_minutes} мин.")
        print("Нажмите Ctrl+C, чтобы остановить мониторинг и вернуться в меню.\n")

        # Сразу выполняем первую проверку при старте
        self.check_all_items()

        try:
            while True:
                schedule.run_pending()
                time.sleep(1)
        except KeyboardInterrupt:
            print("\n[Планировщик] Мониторинг остановлен пользователем.")
            schedule.clear()
