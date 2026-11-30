"""Зіставлення пікової Python-пам’яті базового й потокового режимів."""

import csv
import gc
import tempfile
import tracemalloc
from argparse import ArgumentParser
from collections.abc import Callable
from pathlib import Path

from .analysis import DEFAULT_THRESHOLD, Summary, analyze, analyze_stream
from .loader import FIELDS, iter_readings, load_readings


def _measure(run: Callable[[], Summary]) -> tuple[Summary, int]:
    gc.collect()
    tracemalloc.start()
    try:
        result = run()
        _, peak = tracemalloc.get_traced_memory()
        return result, peak
    finally:
        tracemalloc.stop()


def main() -> int:
    """Згенерувати вхід і порівняти підсумки та пікову пам’ять."""
    parser = ArgumentParser(description="Compare peak Python memory for the same CSV")
    parser.add_argument("--rows", type=int, default=50_000)
    args = parser.parse_args()
    if args.rows <= 0:
        parser.error("--rows must be positive")

    with tempfile.TemporaryDirectory() as directory:
        path = Path(directory) / "large.csv"
        with path.open("w", encoding="utf-8", newline="") as output:
            writer = csv.writer(output)
            writer.writerow(FIELDS)
            for index in range(args.rows):
                writer.writerow(
                    (
                        f"2025-{index % 12 + 1:02}-01",
                        index % 31 - 15,
                        50,
                        1013,
                        index % 20,
                    )
                )
        baseline, baseline_peak = _measure(
            lambda: analyze(load_readings(path), DEFAULT_THRESHOLD)
        )
        streaming, streaming_peak = _measure(
            lambda: analyze_stream(iter_readings(path), DEFAULT_THRESHOLD)
        )

    if baseline != streaming:
        parser.exit(1, "Summary mismatch\n")
    print(
        f"Rows: {args.rows:,} | selected: {baseline['count']:,} | summaries equal: True"
    )
    print(f"Baseline peak: {baseline_peak:,} B")
    print(f"Streaming peak: {streaming_peak:,} B")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
