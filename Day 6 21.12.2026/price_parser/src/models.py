from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass
class TrackedItem:
    """Товар, добавленный пользователем в список отслеживания."""
    id: Optional[int]
    url: str
    title: str
    target_price: Optional[float] = None
    is_active: bool = True
    created_at: Optional[datetime] = None


@dataclass
class RawProductData:
    """Сырые строки, извлеченные напрямую из HTML-кода."""
    title: Optional[str]
    raw_price: Optional[str]
    raw_stock: Optional[str]


@dataclass
class NormalizedProduct:
    """Очищенные и готовые к сохранению в БД данные о товаре."""
    title: str
    price: Optional[float]
    in_stock: bool
