"""Читання та валідація CSV із вимірюваннями."""

import csv
import math
import re
from collections.abc import Iterator
from datetime import date
from pathlib import Path
from typing import TypedDict

from .errors import DataError

FIELDS = ("date", "temperature", "humidity", "pressure", "wind")


class Reading(TypedDict):
    """Типізований словниковий запис метеостанції."""

    date: date
    temperature: float
    humidity: float
    pressure: float
    wind: float


def _value(row: dict[str, str | None], name: str, line: int) -> str:
    value = row.get(name)
    if value is None or not value.strip():
        raise DataError(line, name, "відсутнє значення")
    return value.strip()


def _number(row: dict[str, str | None], name: str, line: int) -> float:
    value = _value(row, name, line)
    try:
        number = float(value)
    except ValueError as error:
        raise DataError(line, name, "очікується число") from error
    if not math.isfinite(number):
        raise DataError(line, name, "очікується скінченне число")
    return number


def _reading(row: dict[str, str | None], line: int) -> Reading:
    value = _value(row, "date", line)
    try:
        if not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", value):
            raise ValueError("очікується YYYY-MM-DD")
        day = date.fromisoformat(value)
    except ValueError as error:
        raise DataError(line, "date", "очікується коректна дата YYYY-MM-DD") from error

    temperature = _number(row, "temperature", line)
    humidity = _number(row, "humidity", line)
    pressure = _number(row, "pressure", line)
    wind = _number(row, "wind", line)
    if not 0 <= humidity <= 100:
        raise DataError(line, "humidity", "допустимий діапазон від 0 до 100")
    if pressure <= 0:
        raise DataError(line, "pressure", "тиск має бути додатним")
    if wind < 0:
        raise DataError(line, "wind", "вітер має бути невід’ємним")
    return Reading(
        date=day,
        temperature=temperature,
        humidity=humidity,
        pressure=pressure,
        wind=wind,
    )


def iter_readings(path: Path) -> Iterator[Reading]:
    """Читати записи послідовно. Файл закривається після завершення ітерації."""
    with path.open(encoding="utf-8", newline="") as source:
        rows = csv.DictReader(source, strict=True)
        try:
            header = rows.fieldnames
            if not header:
                raise DataError(1, "заголовок", "відсутній заголовок CSV")
            for name in FIELDS:
                if name not in header:
                    raise DataError(1, name, "відсутня колонка")
            if tuple(header) != FIELDS:
                raise DataError(1, "заголовок", f"очікується {','.join(FIELDS)}")
            for row in rows:
                if None in row:
                    raise DataError(rows.line_num, "CSV", "зайва клітинка")
                yield _reading(row, rows.line_num)
        except csv.Error as error:
            raise DataError(max(1, rows.reader.line_num), "CSV", str(error)) from error
        except UnicodeDecodeError as error:
            raise DataError(None, "CSV", "очікується UTF-8") from error


def load_readings(path: Path) -> list[Reading]:
    """Завантажити список типізованих записів."""
    return list(iter_readings(path))
