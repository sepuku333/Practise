import logging
import os
from datetime import datetime
from typing import Optional
from src.models import TrackedItem

logger = logging.getLogger(__name__)


class AlertNotifier:
    """Модуль сравнения цен и отправки уведомлений при выгодных изменениях."""

    def __init__(self, alert_log_path: str = "data/alerts.log"):
        self.alert_log_path = alert_log_path
        os.makedirs(os.path.dirname(self.alert_log_path), exist_ok=True)

    def check_and_notify(
        self,
        item: TrackedItem,
        new_price: Optional[float],
        old_price: Optional[float],
    ) -> bool:
        """
        Проверяет условия снижения цены и отправляет уведомление.
        Возвращает True, если сработал хотя бы один триггер.
        """
        if new_price is None:
            return False

        messages = []

        # Условие 1: Цена снизилась по сравнению с прошлым замером
        if old_price is not None and new_price < old_price:
            diff = old_price - new_price
            messages.append(
                f"Цена снизилась на {diff:.2f} (было {old_price:.2f} -> стало {new_price:.2f})"
            )

        # Условие 2: Цена достигла или опустилась ниже целевой (желаемой)
        if item.target_price is not None and new_price <= item.target_price:
            messages.append(
                f"Достигнута целевая цена! Текущая: {new_price:.2f} <= Желаемая: {item.target_price:.2f}"
            )

        if not messages:
            return False

        full_alert = (
            f"\n{'=' * 60}\n"
            f"[УВЕДОМЛЕНИЕ О СНИЖЕНИИ ЦЕНЫ] {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
            f"Товар: {item.title}\n"
            f"Ссылка: {item.url}\n"
            + "\n".join(f" * {msg}" for msg in messages)
            + f"\n{'=' * 60}\n"
        )

        self._send_notification(full_alert)
        return True

    def _send_notification(self, text: str) -> None:
        """Выводит оповещение в консоль и дублирует его в файл data/alerts.log."""
        print(text)
        logger.info(text.strip())
        with open(self.alert_log_path, mode="a", encoding="utf-8") as f:
            f.write(text + "\n")
