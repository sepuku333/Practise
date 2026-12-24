from dataclasses import dataclass

@dataclass
class Transaction:
    id: int
    title: str
    amount: float
    category: str
    tx_type: str  # "income" или "expense"
