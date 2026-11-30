"""Перевірки CSV, контекстного менеджера й консольного інтерфейсу."""

from pathlib import Path

import pytest

from kzp_lab07.cli import main
from kzp_lab07.errors import DataError, ReadingValueError
from kzp_lab07.loader import load_readings, open_measurements
from kzp_lab07.models import DailyReading, StormReading

LAB = Path(__file__).resolve().parents[1]
FIXTURES = LAB / "tests" / "fixtures"
HEADER = "date,temperature,humidity,pressure,wind\n"


def test_base_cli_report_matches_lab06_byte_for_byte(tmp_path: Path, capsys) -> None:
    shared_input = FIXTURES / "lab06-input.csv"
    report = tmp_path / "nested" / "summary.txt"
    expected = (FIXTURES / "lab06-summary.txt").read_bytes()

    assert main([str(shared_input), str(report)]) == 0
    assert report.read_bytes() == expected
    assert capsys.readouterr().out == expected.decode("utf-8")


def test_demo_has_both_subtypes_duplicate_and_danger_report(
    tmp_path: Path, capsys
) -> None:
    sample = LAB / "data" / "input.csv"
    readings = load_readings(sample)
    assert len(readings) == 7
    assert isinstance(readings[0], DailyReading)
    assert isinstance(readings[3], StormReading)
    assert readings[3].wind == 15
    assert readings[3] == readings[-1]

    report = tmp_path / "report.txt"
    assert main([str(sample), str(report), "--threshold", "12", "--danger"]) == 0
    output = capsys.readouterr().out
    assert report.read_text(encoding="utf-8") == output
    assert "Відібрано записів: 3" in output
    assert output.endswith("Небезпечні дні (індекс ≥ 20):\n  2025-02-02: 32.26\n")


def test_empty_input_and_danger(tmp_path: Path, capsys) -> None:
    source = tmp_path / "empty.csv"
    report = tmp_path / "report.txt"
    source.write_text(HEADER, encoding="utf-8")

    assert main([str(source), str(report), "--danger"]) == 0
    result = capsys.readouterr().out
    assert "Відібрано записів: 0" in result
    assert "Мінімальна температура: немає даних" in result
    assert "немає небезпечних днів" in result


@pytest.mark.parametrize(
    ("contents", "line", "field", "cause"),
    [
        ("", 1, "заголовок", None),
        ("date,temperature,humidity,wind\n", 1, "pressure", None),
        (HEADER + "2025-02-02,3,65,1013\n", 2, "wind", None),
        (HEADER + "2025-02-30,3,65,1013,15\n", 2, "date", ValueError),
        (HEADER + "2025-02-02,3,помилка,1013,15\n", 2, "humidity", ValueError),
        (HEADER + "2025-02-02,3,101,1013,15\n", 2, "humidity", ReadingValueError),
        (HEADER + "2025-02-02,3,65,1013,nan\n", 2, "wind", ReadingValueError),
    ],
)
def test_invalid_csv_has_context_and_cli_error(
    tmp_path: Path, capsys, contents: str, line: int, field: str, cause
) -> None:
    source = tmp_path / "invalid.csv"
    report = tmp_path / "report.txt"
    source.write_text(contents, encoding="utf-8")
    with pytest.raises(DataError) as caught:
        load_readings(source)
    assert (caught.value.line, caught.value.field) == (line, field)
    if cause is not None:
        assert isinstance(caught.value.__cause__, cause)

    assert main([str(source), str(report)]) == 1
    assert f"Рядок {line}, поле «{field}»" in capsys.readouterr().err
    assert not report.exists()


def test_report_cannot_overwrite_input(tmp_path: Path) -> None:
    source = tmp_path / "data.csv"
    source.write_bytes(HEADER.encode("utf-8"))
    assert main([str(source), str(source)]) == 1
    assert source.read_bytes() == HEADER.encode("utf-8")


def test_bad_arguments_return_code_two() -> None:
    with pytest.raises(SystemExit) as caught:
        main(["input.csv", "report.txt", "--threshold", "nan"])
    assert caught.value.code == 2


def test_context_manager_closes_file_and_does_not_suppress_exception(
    tmp_path: Path,
) -> None:
    source = tmp_path / "data.csv"
    source.write_text(HEADER, encoding="utf-8")
    error = RuntimeError("test")
    with pytest.raises(RuntimeError) as caught, open_measurements(source) as handle:
        assert not handle.closed
        raise error
    assert handle.closed
    assert caught.value is error
