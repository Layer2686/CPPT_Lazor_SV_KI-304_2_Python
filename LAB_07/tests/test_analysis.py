"""Перевірки рівності, поліморфізму й підсумків."""

from dataclasses import FrozenInstanceError
from datetime import date

import pytest

from kzp_lab07.analysis import (
    DangerousDay,
    DangerReading,
    WeatherSummary,
    analyze,
    dangerous_days,
)
from kzp_lab07.models import DailyReading, StormReading, WeatherReading

DAY = date(2025, 2, 2)


def test_measurements_compare_fields_and_type() -> None:
    first = DailyReading(DAY, 3, 100, 990.4, 15)
    duplicate = DailyReading(DAY, 3, 100, 990.4, 15)
    assert first == duplicate
    assert first != StormReading(DAY, 3, 100, 990.4, 15)
    assert first.__eq__(object()) is NotImplemented

    duplicate.wind = 12.5
    assert first != duplicate
    assert str(first) == "2025-02-02: 3.00 °C, 100.00 %, 990.40 гПа, 15.00 м/с"
    assert repr(first).startswith("DailyReading(date=datetime.date(2025, 2, 2),")


def test_sorting_uses_date_then_values() -> None:
    first = DailyReading(date(2025, 2, 1), 2, 50, 1013, 12)
    cooler = DailyReading(DAY, 1, 50, 1013, 12)
    warmer = DailyReading(DAY, 4, 50, 1013, 12)
    assert sorted([warmer, cooler, first], key=WeatherReading.sort_key) == [
        first,
        cooler,
        warmer,
    ]


def test_summary_preserves_duplicates_and_is_frozen() -> None:
    reading = StormReading(DAY, 3, 100, 990.4, 15)
    near_threshold = DailyReading(DAY, -9, 65, 1013, 10.5)
    warmer = DailyReading(DAY, 6, 55, 1011, 11)
    summary = analyze([reading, reading, near_threshold, warmer])

    assert summary == WeatherSummary(3, 3.0, 6.0, (("2025-02", 4.0),))
    with pytest.raises(FrozenInstanceError):
        summary.count = 4


def test_danger_index_uses_wind_pressure_and_subtype() -> None:
    daily = DailyReading(DAY, 3, 40, 1003, 12)
    storm = StormReading(DAY, 3, 40, 1003, 15)

    assert daily.danger_index() == 13
    assert storm.danger_index() == 31
    assert StormReading(DAY, 3, 40, 1023, 15).danger_index() == 30
    assert dangerous_days([daily, storm]) == (DangerousDay(DAY, 31),)


def test_danger_summary_uses_protocol_and_inclusive_threshold() -> None:
    class TestReading:
        date = DAY

        def danger_index(self) -> float:
            return 20.0

    protocol_reading: DangerReading = TestReading()
    assert dangerous_days([protocol_reading]) == (DangerousDay(DAY, 20),)
    storm = StormReading(DAY, 3, 40, 1013, 15)
    assert dangerous_days([storm, protocol_reading]) == (DangerousDay(DAY, 30),)


def test_empty_analyses() -> None:
    assert analyze([]) == WeatherSummary(0, None, None, ())
    assert dangerous_days([]) == ()
