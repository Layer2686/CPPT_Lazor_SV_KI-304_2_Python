"""Детерміноване форматування і запис текстового звіту."""

from pathlib import Path

from .analysis import Summary


def _temperature(value: float | None) -> str:
    return "немає даних" if value is None else f"{value:.2f} °C"


def render_report(summary: Summary, threshold: float) -> str:
    """Створити звіт із впорядкованими місяцями та завершальним LF."""
    months = sorted(summary["months"])
    lines = [
        "Метеостанція · аналіз вимірювань",
        f"Відбір: вітер > {threshold} м/с",
        f"Відібрано записів: {summary['count']}",
        f"Місяці: {', '.join(months) or 'немає даних'}",
        f"Мінімальна температура: {_temperature(summary['minimum'])}",
        f"Максимальна температура: {_temperature(summary['maximum'])}",
        "Середня температура за місяцями:",
    ]
    for month in months:
        lines.append(f"  {month}: {_temperature(summary['averages'][month])}")
    if not months:
        lines.append("  немає даних")
    return "\n".join(lines) + "\n"


def write_report(path: Path, content: str) -> None:
    """Записати український звіт у UTF-8 з однаковими переносами на всіх ОС."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="\n") as output:
        output.write(content)
