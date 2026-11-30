"""Помилки вхідних даних метеостанції."""


class ReadingValueError(ValueError):
    """Хибне значення конкретного поля моделі."""

    def __init__(self, field: str, detail: str) -> None:
        self.field = field
        self.detail = detail
        super().__init__(f"{field}: {detail}")


class DataError(ValueError):
    """Очікувана помилка структури або значення CSV."""

    def __init__(self, line: int | None, field: str, detail: str) -> None:
        self.line = line
        self.field = field
        context = f"Рядок {line}, поле" if line is not None else "Поле"
        super().__init__(f"{context} «{field}»: {detail}")
