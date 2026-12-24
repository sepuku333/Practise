import csv
import json
from dataclasses import asdict
from typing import List
from models import Transaction

def export_to_json(transactions: List[Transaction], filepath: str) -> None:
    data = [asdict(tx) for tx in transactions]
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def export_to_csv(transactions: List[Transaction], filepath: str) -> None:
    fieldnames = ["id", "title", "amount", "category", "tx_type"]
    with open(filepath, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for tx in transactions:
            writer.writerow(asdict(tx))
