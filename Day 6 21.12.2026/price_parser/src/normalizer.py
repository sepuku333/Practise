import re
from typing import Optional
from src.models import RawProductData, NormalizedProduct


class DataNormalizer:
    """Модуль очистки текстовых данных и преобразования форматов."""

    def normalize(self, raw_data: RawProductData) -> NormalizedProduct:
        """Преобразует сырые данные в типизированную модель."""
        title = self.normalize_title(raw_data.title)
        price = self.normalize_price(raw_data.raw_price)
        in_stock = self.normalize_stock(raw_data.raw_stock)

        return NormalizedProduct(
            title=title,
            price=price,
            in_stock=in_stock,
        )

    @staticmethod
    def normalize_title(raw_title: Optional[str]) -> str:
        """Убирает лишние пробелы и переносы строк из названия."""
        if not raw_title:
            return "Неизвестный товар"
        return " ".join(raw_title.split())

    @staticmethod
    def normalize_price(raw_price: Optional[str]) -> Optional[float]:
        """Очищает цену от валют/пробелов через Regex и приводит к float."""
        if not raw_price:
            return None

        # Удаляем все символы, кроме цифр, точки и запятой
        cleaned = re.sub(r"[^\d.,]", "", raw_price)
        if not cleaned:
            return None

        # Заменяем запятую на точку для корректного преобразования во float
        cleaned = cleaned.replace(",", ".")

        # На случай, если в строке было несколько точек (например, разделитель тысяч)
        if cleaned.count(".") > 1:
            parts = cleaned.split(".")
            cleaned = "".join(parts[:-1]) + "." + parts[-1]

        try:
            return round(float(cleaned), 2)
        except ValueError:
            return None

    @staticmethod
    def normalize_stock(raw_stock: Optional[str]) -> bool:
        """Определяет наличие товара по текстовому статусу."""
        if not raw_stock:
            return False

        text = raw_stock.lower()
        positive_markers = ("in stock", "в наличии", "есть в наличии", "available")
        negative_markers = ("out of stock", "нет в наличии", "отсутствует", "sold out")

        if any(marker in text for marker in negative_markers):
            return False
        return any(marker in text for marker in positive_markers)
