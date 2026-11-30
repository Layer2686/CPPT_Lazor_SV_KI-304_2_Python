"""Модель вимірювання метеостанції."""

from datetime import date as Date
from datetime import datetime
from math import isfinite


def _finite_number(value: float, field: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError(f"{field}: очікується число")
    try:
        number = float(value)
    except OverflowError as error:
        raise ValueError(f"{field}: очікується скінченне число") from error
    if not isfinite(number):
        raise ValueError(f"{field}: очікується скінченне число")
    return number


class WeatherReading:
    """Метеовимірювання за одну календарну дату."""

    def __init__(
        self,
        date: Date,
        temperature: float,
        humidity: float,
        pressure: float,
        wind: float,
    ) -> None:
        """Створити вимірювання, перевіривши всі початкові значення."""
        if not isinstance(date, Date) or isinstance(date, datetime):
            raise TypeError("date: очікується календарна дата")

        temperature = _finite_number(temperature, "temperature")
        humidity = _finite_number(humidity, "humidity")
        pressure = _finite_number(pressure, "pressure")
        if not 0 <= humidity <= 100:
            raise ValueError("humidity: допустимий діапазон від 0 до 100")
        if pressure <= 0:
            raise ValueError("pressure: тиск має бути додатним")

        self.date = date
        self.temperature = temperature
        self.humidity = humidity
        self.pressure = pressure
        self.wind = wind

    @property
    def wind(self) -> float:
        """Повернути швидкість вітру в м/с."""
        return self._wind

    @wind.setter
    def wind(self, value: float) -> None:
        """Зберегти скінченну невід’ємну швидкість вітру."""
        wind = _finite_number(value, "wind")
        if wind < 0:
            raise ValueError("wind: вітер має бути невід’ємним")
        self._wind = wind
