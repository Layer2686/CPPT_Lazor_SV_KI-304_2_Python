"""Перетворення рядків CSV на об’єкти вимірювань."""

import csv
import re
from collections.abc import Iterator
from contextlib import contextmanager
from datetime import date
from pathlib import Path
from typing import TextIO

from .errors import DataError, ReadingValueError
from .models import STORM_WIND, DailyReading, StormReading

FIELDS = ("date", "temperature", "humidity", "pressure", "wind")


@contextmanager
def open_measurements(path: Path) -> Iterator[TextIO]:
    """Відкрити джерело CSV і закрити його навіть у разі винятку."""
    source = path.open(encoding="utf-8", newline="")
    try:
        yield source
    finally:
        source.close()


def _value(row: dict[str, str | None], field: str, line: int) -> str:
    value = row.get(field)
    if value is None or not value.strip():
        raise DataError(line, field, "відсутнє значення")
    return value.strip()


def _number(row: dict[str, str | None], field: str, line: int) -> float:
    value = _value(row, field, line)
    try:
        return float(value)
    except ValueError as error:
        raise DataError(line, field, "очікується число") from error


def _reading(row: dict[str, str | None], line: int) -> DailyReading | StormReading:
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
    reading_type = StormReading if wind >= STORM_WIND else DailyReading
    try:
        return reading_type(day, temperature, humidity, pressure, wind)
    except ReadingValueError as error:
        raise DataError(line, error.field, error.detail) from error


def load_readings(path: Path) -> list[DailyReading | StormReading]:
    """Прочитати об’єкти або повідомити про перший хибний рядок."""
    with open_measurements(path) as source:
        rows = csv.DictReader(source, strict=True)
        try:
            header = rows.fieldnames
            if not header:
                raise DataError(1, "заголовок", "відсутній заголовок CSV")
            for field in FIELDS:
                if field not in header:
                    raise DataError(1, field, "відсутня колонка")
            if tuple(header) != FIELDS:
                raise DataError(1, "заголовок", f"очікується {','.join(FIELDS)}")

            readings = []
            for row in rows:
                if None in row:
                    raise DataError(rows.line_num, "CSV", "зайва клітинка")
                readings.append(_reading(row, rows.line_num))
            return readings
        except csv.Error as error:
            raise DataError(max(1, rows.reader.line_num), "CSV", str(error)) from error
        except UnicodeDecodeError as error:
            raise DataError(None, "CSV", "очікується UTF-8") from error
