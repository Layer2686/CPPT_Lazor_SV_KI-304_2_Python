"""Детерміноване форматування і запис текстового звіту."""

from pathlib import Path

from .analysis import DANGER_THRESHOLD, DangerousDay, WeatherSummary


def _temperature(value: float | None) -> str:
    return "немає даних" if value is None else f"{value:.2f} °C"


def render_report(summary: WeatherSummary, threshold: float) -> str:
    """Створити звіт із впорядкованими місяцями та завершальним LF."""
    months = [month for month, _ in summary.monthly_averages]
    lines = [
        "Метеостанція · аналіз вимірювань",
        f"Відбір: вітер > {threshold} м/с",
        f"Відібрано записів: {summary.count}",
        f"Місяці: {', '.join(months) or 'немає даних'}",
        f"Мінімальна температура: {_temperature(summary.minimum)}",
        f"Максимальна температура: {_temperature(summary.maximum)}",
        "Середня температура за місяцями:",
    ]
    for month, average in summary.monthly_averages:
        lines.append(f"  {month}: {_temperature(average)}")
    if not months:
        lines.append("  немає даних")
    return "\n".join(lines) + "\n"


def render_danger(days: tuple[DangerousDay, ...]) -> str:
    """Сформувати окремий блок небезпечних дат."""
    lines = [f"Небезпечні дні (індекс ≥ {DANGER_THRESHOLD:g}):"]
    lines.extend(f"  {day.date}: {day.index:.2f}" for day in days)
    if not days:
        lines.append("  немає небезпечних днів")
    return "\n".join(lines) + "\n"


def write_report(path: Path, content: str) -> None:
    """Записати український звіт у UTF-8 з однаковими переносами на всіх ОС."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="\n") as output:
        output.write(content)
