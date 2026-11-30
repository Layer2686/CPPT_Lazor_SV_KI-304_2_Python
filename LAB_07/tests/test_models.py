"""Перевірки конструктора та властивості вимірювання."""

from datetime import date, datetime

import pytest

from kzp_lab07.models import WeatherReading


@pytest.mark.parametrize("humidity", [0, 100])
def test_constructor_stores_valid_values(humidity: float) -> None:
    day = date(2025, 1, 25)
    reading = WeatherReading(day, -6.5, humidity, 997.8, 12.5)

    assert reading.date == day
    assert reading.temperature == -6.5
    assert reading.humidity == humidity
    assert reading.pressure == 997.8
    assert reading.wind == 12.5


@pytest.mark.parametrize(
    ("field", "value", "error"),
    [
        ("date", "2025-01-25", TypeError),
        ("date", datetime(2025, 1, 25), TypeError),
        ("temperature", float("inf"), ValueError),
        ("humidity", -0.01, ValueError),
        ("humidity", 100.01, ValueError),
        ("pressure", 0, ValueError),
        ("wind", -1, ValueError),
    ],
)
def test_constructor_rejects_invalid_fields(
    field: str, value: object, error: type[Exception]
) -> None:
    fields = {
        "date": date(2025, 1, 25),
        "temperature": -6.5,
        "humidity": 91,
        "pressure": 997.8,
        "wind": 12.5,
    }
    fields[field] = value
    with pytest.raises(error, match=field):
        WeatherReading(**fields)


@pytest.mark.parametrize("value", [0, 15, 12.5])
def test_wind_setter_accepts_valid_values(value: float) -> None:
    reading = WeatherReading(date(2025, 1, 25), -6.5, 91, 997.8, 7.5)

    reading.wind = value

    assert reading.wind == value


@pytest.mark.parametrize(
    ("value", "error"),
    [
        (-0.01, ValueError),
        (float("nan"), ValueError),
        (float("inf"), ValueError),
        (10**400, ValueError),
        (True, TypeError),
        ("12.5", TypeError),
    ],
)
def test_wind_setter_keeps_previous_value_after_error(
    value: object, error: type[Exception]
) -> None:
    reading = WeatherReading(date(2025, 1, 25), -6.5, 91, 997.8, 7.5)

    with pytest.raises(error, match="wind"):
        reading.wind = value

    assert reading.wind == 7.5
