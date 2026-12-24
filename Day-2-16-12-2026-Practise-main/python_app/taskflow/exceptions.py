class TaskFlowError(Exception):
    """Базовое исключение приложения."""


class ValidationError(TaskFlowError):
    """Некорректные данные задачи."""


class TaskNotFoundError(TaskFlowError):
    """Задача с указанным ID не найдена."""


class StorageError(TaskFlowError):
    """Ошибка чтения или записи файла хранилища."""
