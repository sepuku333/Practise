import csv
import os
import sqlite3
from datetime import datetime
from typing import List, Optional, Tuple
from src.models import TrackedItem


class PriceRepository:
    """Модуль взаимодействия с БД SQLite и генерации отчетов в CSV."""

    def __init__(self, db_path: str = "data/prices.db"):
        self.db_path = db_path
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        self._init_db()

    def _get_connection(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON;")
        return conn

    def _init_db(self) -> None:
        """Создает таблицы tracked_items и price_history, если их еще нет."""
        with self._get_connection() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS tracked_items (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    url TEXT UNIQUE NOT NULL,
                    title TEXT NOT NULL,
                    target_price REAL,
                    is_active BOOLEAN NOT NULL DEFAULT 1,
                    created_at DATETIME NOT NULL
                );
                """
            )
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS price_history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    item_id INTEGER NOT NULL,
                    price REAL,
                    in_stock BOOLEAN NOT NULL,
                    checked_at DATETIME NOT NULL,
                    FOREIGN KEY (item_id) REFERENCES tracked_items(id) ON DELETE CASCADE
                );
                """
            )

    def add_item(
        self, url: str, title: str = "Новый товар", target_price: Optional[float] = None
    ) -> Optional[int]:
        """Добавляет URL в список отслеживания. Возвращает ID записи или None при дубликате."""
        now = datetime.now().isoformat(timespec="seconds")
        try:
            with self._get_connection() as conn:
                cursor = conn.execute(
                    """
                    INSERT INTO tracked_items (url, title, target_price, is_active, created_at)
                    VALUES (?, ?, ?, 1, ?)
                    """,
                    (url.strip(), title.strip(), target_price, now),
                )
                return cursor.lastrowid
        except sqlite3.IntegrityError:
            return None

    def remove_item(self, item_id: int) -> bool:
        """Удаляет товар (и его историю цен) по ID."""
        with self._get_connection() as conn:
            cursor = conn.execute("DELETE FROM tracked_items WHERE id = ?", (item_id,))
            return cursor.rowcount > 0

    def update_item_title(self, item_id: int, new_title: str) -> None:
        """Обновляет название товара, если при первом парсинге оно уточнилось."""
        with self._get_connection() as conn:
            conn.execute(
                "UPDATE tracked_items SET title = ? WHERE id = ?",
                (new_title, item_id),
            )

    def get_active_items(self) -> List[TrackedItem]:
        """Возвращает список всех активных товаров для обхода."""
        with self._get_connection() as conn:
            rows = conn.execute(
                "SELECT * FROM tracked_items WHERE is_active = 1 ORDER BY id"
            ).fetchall()

        return [
            TrackedItem(
                id=row["id"],
                url=row["url"],
                title=row["title"],
                target_price=row["target_price"],
                is_active=bool(row["is_active"]),
                created_at=datetime.fromisoformat(row["created_at"]),
            )
            for row in rows
        ]

    def get_last_price(self, item_id: int) -> Optional[float]:
        """Возвращает последнюю зафиксированную цену товара (если замеры уже были)."""
        with self._get_connection() as conn:
            row = conn.execute(
                """
                SELECT price FROM price_history
                WHERE item_id = ? AND price IS NOT NULL
                ORDER BY checked_at DESC, id DESC
                LIMIT 1
                """,
                (item_id,),
            ).fetchone()
        return float(row["price"]) if row else None

    def save_price_record(
        self, item_id: int, price: Optional[float], in_stock: bool
    ) -> None:
        """Сохраняет новый замер цены и наличия с отметкой времени."""
        now = datetime.now().isoformat(timespec="seconds")
        with self._get_connection() as conn:
            conn.execute(
                """
                INSERT INTO price_history (item_id, price, in_stock, checked_at)
                VALUES (?, ?, ?, ?)
                """,
                (item_id, price, int(in_stock), now),
            )

    def get_history_for_item(self, item_id: int) -> List[Tuple]:
        """Возвращает всю историю цен по конкретному товару."""
        with self._get_connection() as conn:
            rows = conn.execute(
                """
                SELECT t.title, t.url, h.price, h.in_stock, h.checked_at
                FROM price_history h
                JOIN tracked_items t ON h.item_id = t.id
                WHERE h.item_id = ?
                ORDER BY h.checked_at ASC
                """,
                (item_id,),
            ).fetchall()
        return [tuple(row) for row in rows]

    def export_to_csv(
        self, output_path: str = "data/export.csv", item_id: Optional[int] = None
    ) -> int:
        """
        Выгружает историю цен в CSV с разделителем ';' для Excel.
        Если item_id не указан, выгружает историю по всем товарам.
        Возвращает количество выгруженных строк.
        """
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        query = """
            SELECT t.id, t.title, t.url, h.price, h.in_stock, h.checked_at
            FROM price_history h
            JOIN tracked_items t ON h.item_id = t.id
        """
        params: tuple = ()
        if item_id is not None:
            query += " WHERE t.id = ?"
            params = (item_id,)
        query += " ORDER BY h.checked_at DESC"

        with self._get_connection() as conn:
            rows = conn.execute(query, params).fetchall()

        with open(output_path, mode="w", newline="", encoding="utf-8-sig") as f:
            writer = csv.writer(f, delimiter=";")
            writer.writerow(
                ["ID товара", "Название", "Ссылка", "Цена", "В наличии", "Дата и время замера"]
            )
            for row in rows:
                price_str = f"{row['price']:.2f}".replace(".", ",") if row["price"] is not None else "Нет цены"
                stock_str = "Да" if row["in_stock"] else "Нет"
                writer.writerow(
                    [row["id"], row["title"], row["url"], price_str, stock_str, row["checked_at"]]
                )

        return len(rows)
