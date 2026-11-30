"""Модель вимірювання метеостанції."""

from datetime import date as Date
from datetime import datetime
from math import isfinite

from .errors import ReadingValueError

STORM_WIND = 15.0


def _finite_number(value: float, field: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError(f"{field}: очікується число")
    try:
        number = float(value)
    except OverflowError as error:
        raise ReadingValueError(field, "очікується скінченне число") from error
    if not isfinite(number):
        raise ReadingValueError(field, "очікується скінченне число")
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
            raise ReadingValueError("humidity", "допустимий діапазон від 0 до 100")
        if pressure <= 0:
            raise ReadingValueError("pressure", "тиск має бути додатним")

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
            raise ReadingValueError("wind", "вітер має бути невід’ємним")
        self._wind = wind

    def sort_key(self) -> tuple[Date, float, float, float, float]:
        """Упорядкувати за датою, потім за значеннями вимірювання."""
        return self.date, self.temperature, self.humidity, self.pressure, self.wind

    def __eq__(self, other: object) -> bool:
        """Вважати рівними вимірювання одного підтипу з тими самими полями."""
        if not isinstance(other, WeatherReading) or type(self) is not type(other):
            return NotImplemented
        return self.sort_key() == other.sort_key()

    def __str__(self) -> str:
        return (
            f"{self.date}: {self.temperature:.2f} °C, {self.humidity:.2f} %, "
            f"{self.pressure:.2f} гПа, {self.wind:.2f} м/с"
        )

    def __repr__(self) -> str:
        return (
            f"{type(self).__name__}(date={self.date!r}, temperature={self.temperature!r}, "
            f"humidity={self.humidity!r}, pressure={self.pressure!r}, wind={self.wind!r})"
        )

    def _pressure_bonus(self) -> float:
        return max(0.0, (1013.0 - self.pressure) / 10)


class DailyReading(WeatherReading):
    """Звичайне вимірювання."""

    def danger_index(self) -> float:
        """Додати поправку за низький тиск до швидкості вітру."""
        return self.wind + self._pressure_bonus()


class StormReading(WeatherReading):
    """Штормове вимірювання."""

    def danger_index(self) -> float:
        """Додати поправку за низький тиск до подвоєної швидкості вітру."""
        return 2 * self.wind + self._pressure_bonus()
