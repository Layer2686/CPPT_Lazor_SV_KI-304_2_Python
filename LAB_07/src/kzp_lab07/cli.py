"""Точка входу командного рядка для LAB_07."""

import math
import sys
from argparse import ArgumentParser, ArgumentTypeError
from importlib.metadata import version
from io import TextIOWrapper
from pathlib import Path

from .analysis import DEFAULT_THRESHOLD, analyze, dangerous_days
from .errors import DataError
from .loader import load_readings
from .reporting import render_danger, render_report, write_report


def _threshold(text: str) -> float:
    try:
        value = float(text)
    except ValueError as error:
        raise ArgumentTypeError("поріг має бути числом") from error
    if not math.isfinite(value) or value < 0:
        raise ArgumentTypeError("поріг має бути скінченним невід’ємним числом")
    return value


def _same_file(source: Path, destination: Path) -> bool:
    try:
        return source.resolve() == destination.resolve() or (
            destination.exists() and source.samefile(destination)
        )
    except RuntimeError as error:
        # На Python 3.11–3.12 циклічне посилання в resolve дає RuntimeError.
        raise OSError("не вдалося зіставити шляхи файлів") from error


def main(argv: list[str] | None = None) -> int:
    """Прочитати CSV, записати та показати звіт. Коди CLI — 0, 1 та 2."""
    for stream in (sys.stdout, sys.stderr):
        if isinstance(stream, TextIOWrapper):
            stream.reconfigure(encoding="utf-8")
    parser = ArgumentParser(
        prog="kzp-lab07", description="Об’єктний аналіз CSV метеостанції"
    )
    parser.add_argument("--version", action="version", version=version("kzp-lab07"))
    parser.add_argument("input", type=Path, metavar="INPUT", help="вхідний CSV-файл")
    parser.add_argument("output", type=Path, metavar="OUTPUT", help="вихідний звіт")
    parser.add_argument(
        "--threshold", type=_threshold, default=DEFAULT_THRESHOLD, help="поріг вітру"
    )
    parser.add_argument("--danger", action="store_true", help="показати небезпечні дні")
    args = parser.parse_args(argv)

    try:
        if _same_file(args.input, args.output):
            print(
                "Помилка: вхідний CSV та вихідний звіт мають бути різними файлами",
                file=sys.stderr,
            )
            return 1
        readings = load_readings(args.input)
        summary = analyze(readings, args.threshold)
        report = render_report(summary, args.threshold)
        if args.danger:
            report += render_danger(dangerous_days(readings))
        write_report(args.output, report)
    except (DataError, OSError) as error:
        print(f"Помилка: {error}", file=sys.stderr)
        return 1
    print(report, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
