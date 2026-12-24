ALLOWED_TYPES = {"income", "expense"}

def validate_transaction(title: str, amount: float, category: str, tx_type: str) -> tuple[bool, str]:
    if not title or not title.strip():
        return False, "Ошибка: название операции не может быть пустым."
    if amount <= 0:
        return False, "Ошибка: сумма должна быть строго больше нуля."
    if not category or not category.strip():
        return False, "Ошибка: категория не может быть пустой."
    if tx_type not in ALLOWED_TYPES:
        return False, "Ошибка: тип операции должен быть 'income' или 'expense'."
    return True, "OK"
