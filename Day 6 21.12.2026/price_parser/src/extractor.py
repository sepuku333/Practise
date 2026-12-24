from typing import Optional
from bs4 import BeautifulSoup
from src.models import RawProductData


class HtmlExtractor:
    """Модуль разбора DOM-дерева (HTML) для извлечения данных о товаре."""

    def __init__(
        self,
        title_selector: str = "div.product_main h1",
        price_selector: str = "div.product_main p.price_color",
        stock_selector: str = "div.product_main p.instock.availability",
    ):
        self.title_selector = title_selector
        self.price_selector = price_selector
        self.stock_selector = stock_selector

    def extract(self, html: str) -> RawProductData:
        """Извлекает сырые данные из HTML-строки без обращения к сети."""
        if not html or not html.strip():
            return RawProductData(title=None, raw_price=None, raw_stock=None)

        soup = BeautifulSoup(html, "html.parser")

        title = self._extract_text(soup, self.title_selector)
        raw_price = self._extract_text(soup, self.price_selector)
        raw_stock = self._extract_text(soup, self.stock_selector)

        return RawProductData(
            title=title,
            raw_price=raw_price,
            raw_stock=raw_stock,
        )

    @staticmethod
    def _extract_text(soup: BeautifulSoup, selector: str) -> Optional[str]:
        """Безопасно ищет элемент по CSS-селектору и возвращает его текст."""
        element = soup.select_one(selector)
        if element:
            return element.get_text(strip=True)
        return None
