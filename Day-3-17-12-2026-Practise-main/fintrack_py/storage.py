from typing import List
from models import Transaction

class MemoryStorage:
    def __init__(self):
        self._items: List[Transaction] = []
        self._next_id: int = 1

    def add(self, title: str, amount: float, category: str, tx_type: str) -> Transaction:
        tx = Transaction(self._next_id, title, amount, category, tx_type)
        self._items.append(tx)
        self._next_id += 1
        return tx

    def get_all(self) -> List[Transaction]:
        return list(self._items)
