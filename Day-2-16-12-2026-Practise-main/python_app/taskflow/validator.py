from .exceptions import ValidationError


def validate_task(title: str, priority: int) -> str:
    clean = title.strip()
    if len(clean) < 3:
        raise ValidationError("Заголовок должен содержать минимум 3 символа")
    if priority not in (1, 2, 3, 4):
        raise ValidationError("Приоритет должен быть числом от 1 до 4")
    return clean
