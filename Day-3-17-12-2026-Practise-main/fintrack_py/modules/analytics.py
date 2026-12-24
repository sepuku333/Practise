from typing import List, Dict
from models import Transaction

def expenses_by_category(transactions: List[Transaction]) -> Dict[str, float]:
    summary: Dict[str, float] = {}
    for tx in transactions:
        if tx.tx_type == "expense":
            summary[tx.category] = summary.get(tx.category, 0.0) + tx.amount
    return summary

def calculate_totals(transactions: List[Transaction]) -> Dict[str, float]:
    income = sum(tx.amount for tx in transactions if tx.tx_type == "income")
    expense = sum(tx.amount for tx in transactions if tx.tx_type == "expense")
    return {
        "income": income,
        "expense": expense,
        "balance": income - expense
    }
