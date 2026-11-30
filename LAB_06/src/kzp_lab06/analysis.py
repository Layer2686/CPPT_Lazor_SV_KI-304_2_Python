"""Відбір вимірювань і температурні агрегати."""

from collections.abc import Iterable
from fractions import Fraction
from itertools import filterfalse
from typing import TypedDict

from .loader import Reading

DEFAULT_THRESHOLD = 10.5


class Summary(TypedDict):
    """Підсумок вимірювань, що пройшли відбір."""

    count: int
    months: set[str]
    averages: dict[str, float]
    minimum: float | None
    maximum: float | None


def select_readings(
    records: Iterable[Reading],
    *additional: Reading,
    threshold: float = DEFAULT_THRESHOLD,
    **named: Reading,
) -> list[Reading]:
    """Відібрати записи із джерела, окремих і названих аргументів."""
    return [
        row
        for group in (records, additional, named.values())
        for row in group
        if row["wind"] > threshold
    ]


def _aggregate(selected: Iterable[Reading]) -> Summary:
    totals: dict[str, Fraction] = {}
    counts: dict[str, int] = {}
    low = high = None
    count = 0
    for row in selected:
        month = row["date"].isoformat()[:7]
        temperature = row["temperature"]
        # Точна сума не переповнюється на великих скінченних температурах.
        totals[month] = totals.get(month, Fraction()) + Fraction(temperature)
        counts[month] = counts.get(month, 0) + 1
        low = temperature if low is None else min(low, temperature)
        high = temperature if high is None else max(high, temperature)
        count += 1
    return Summary(
        count=count,
        months=set(totals),
        averages={
            month: float(total / counts[month]) for month, total in totals.items()
        },
        minimum=low,
        maximum=high,
    )


def analyze(
    records: Iterable[Reading], threshold: float = DEFAULT_THRESHOLD
) -> Summary:
    """Побудувати підсумок із проміжного списку вибраних записів."""
    return _aggregate(select_readings(records, threshold=threshold))


def analyze_stream(
    records: Iterable[Reading], threshold: float = DEFAULT_THRESHOLD
) -> Summary:
    """Побудувати той самий підсумок за один прохід без списку записів."""
    return _aggregate(filterfalse(lambda row: row["wind"] <= threshold, records))
