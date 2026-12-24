import os
import unittest
from src.extractor import HtmlExtractor
from src.normalizer import DataNormalizer

FIXTURES_DIR = os.path.join(os.path.dirname(__file__), "fixtures")


class TestHtmlExtractorAndNormalizer(unittest.TestCase):
    """Модульные тесты парсера (HtmlExtractor) и нормализатора (DataNormalizer)."""

    def setUp(self) -> None:
        self.extractor = HtmlExtractor()
        self.normalizer = DataNormalizer()

    def _load_fixture(self, filename: str) -> str:
        filepath = os.path.join(FIXTURES_DIR, filename)
        with open(filepath, mode="r", encoding="utf-8") as f:
            return f.read()

    def test_extract_and_normalize_in_stock(self) -> None:
        """Проверка парсинга и очистки обычной карточки товара в наличии."""
        html = self._load_fixture("book_in_stock.html")
        raw = self.extractor.extract(html)
        product = self.normalizer.normalize(raw)

        self.assertEqual(product.title, "A Light in the Attic")
        self.assertEqual(product.price, 51.77)
        self.assertTrue(product.in_stock)

    def test_extract_and_normalize_out_of_stock_ru(self) -> None:
        """Проверка очистки цены с пробелами/символом ₽ и статуса 'Нет в наличии'."""
        html = self._load_fixture("book_out_of_stock.html")
        raw = self.extractor.extract(html)
        product = self.normalizer.normalize(raw)

        self.assertEqual(product.title, "Редкая коллекционная книга")
        self.assertEqual(product.price, 12500.50)
        self.assertFalse(product.in_stock)

    def test_broken_layout_does_not_crash(self) -> None:
        """Проверка устойчивости к ошибкам при изменении верстки или пустом HTML."""
        broken_html = "<html><body><div>Страница без нужных тегов</div></body></html>"
        raw = self.extractor.extract(broken_html)
        product = self.normalizer.normalize(raw)

        self.assertEqual(product.title, "Неизвестный товар")
        self.assertIsNone(product.price)
        self.assertFalse(product.in_stock)

    def test_normalizer_price_formats(self) -> None:
        """Проверка различных форматов строк с ценами."""
        self.assertEqual(self.normalizer.normalize_price("1 990 руб."), 1990.0)
        self.assertEqual(self.normalizer.normalize_price("£12.50"), 12.5)
        self.assertEqual(self.normalizer.normalize_price("450,99 ₽"), 450.99)
        self.assertIsNone(self.normalizer.normalize_price("Цена по запросу"))
        self.assertIsNone(self.normalizer.normalize_price(None))


if __name__ == "__main__":
    unittest.main()
