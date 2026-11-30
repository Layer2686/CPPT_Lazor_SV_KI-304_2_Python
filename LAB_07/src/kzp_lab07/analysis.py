"""Агрегування температури й відбір небезпечних днів."""

from collections.abc import Iterable
from dataclasses import dataclass
from datetime import date
from fractions import Fraction
from typing import Protocol

from .models import WeatherReading

DEFAULT_THRESHOLD = 10.5
DANGER_THRESHOLD = 20.0


class DangerReading(Protocol):
    """Дані, потрібні для аналізу небезпеки."""

    @property
    def date(self) -> date:
        """Дата вимірювання."""
        ...

    def danger_index(self) -> float:
        """Індекс небезпеки вимірювання."""
        ...


@dataclass(frozen=True)
class WeatherSummary:
    """Кількість, екстремуми та середня температура за місяцями."""

    count: int
    minimum: float | None
    maximum: float | None
    monthly_averages: tuple[tuple[str, float], ...]


@dataclass(frozen=True)
class DangerousDay:
    """Дата та найбільший індекс небезпеки за цю дату."""

    date: date
    index: float


def analyze(
    readings: Iterable[WeatherReading], threshold: float = DEFAULT_THRESHOLD
) -> WeatherSummary:
    """Обчислити ті самі показники, що й у LAB_06."""
    totals: dict[str, Fraction] = {}
    counts: dict[str, int] = {}
    minimum = maximum = None
    count = 0
    for reading in readings:
        if reading.wind <= threshold:
            continue
        month = reading.date.isoformat()[:7]
        temperature = reading.temperature
        totals[month] = totals.get(month, Fraction()) + Fraction(temperature)
        counts[month] = counts.get(month, 0) + 1
        minimum = temperature if minimum is None else min(minimum, temperature)
        maximum = temperature if maximum is None else max(maximum, temperature)
        count += 1

    monthly_averages = tuple(
        (month, float(totals[month] / counts[month])) for month in sorted(totals)
    )
    return WeatherSummary(count, minimum, maximum, monthly_averages)


def dangerous_days(
    readings: Iterable[DangerReading], threshold: float = DANGER_THRESHOLD
) -> tuple[DangerousDay, ...]:
    """Повернути небезпечні дати за зростанням із найбільшим індексом за день."""
    maximums: dict[date, float] = {}
    for reading in readings:
        index = reading.danger_index()
        if index >= threshold:
            maximums[reading.date] = max(maximums.get(reading.date, index), index)
    return tuple(DangerousDay(day, maximums[day]) for day in sorted(maximums))
