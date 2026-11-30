"""Поведінкові перевірки CSV, відбору, звіту й помилок."""

import csv
from pathlib import Path

import pytest

from kzp_lab06.analysis import analyze, analyze_stream, select_readings
from kzp_lab06.cli import main
from kzp_lab06.errors import DataError
from kzp_lab06.loader import iter_readings, load_readings

HEADER = "date,temperature,humidity,pressure,wind\n"
DATA = Path(__file__).resolve().parents[1] / "data" / "input.csv"
EXPECTED = """Метеостанція · аналіз вимірювань
Відбір: вітер > 10.5 м/с
Відібрано записів: 3
Місяці: 2025-01, 2025-02
Мінімальна температура: 1.50 °C
Максимальна температура: 4.50 °C
Середня температура за місяцями:
  2025-01: 1.50 °C
  2025-02: 3.75 °C
"""


def test_threshold_duplicates_and_named_arguments():
    records = load_readings(DATA)
    assert records[0]["date"].isoformat() == "2025-01-03"
    assert select_readings([records[1]], records[2], extra=records[3]) == [
        records[2],
        records[3],
    ]

    duplicated = [*records, records[3]]
    result = analyze(duplicated)
    assert result["count"] == 4
    assert result["months"] == {"2025-01", "2025-02"}
    assert result["averages"] == {"2025-01": 1.5, "2025-02": 3.5}
    assert result == analyze_stream(iter(duplicated))


def test_empty_dataset_and_empty_selection(tmp_path):
    path = tmp_path / "empty.csv"
    path.write_text(HEADER, encoding="utf-8")
    assert load_readings(path) == []
    result = analyze_stream(iter_readings(path))
    assert result == analyze(load_readings(DATA), threshold=100)
    assert result["count"] == 0
    assert result["minimum"] is None
    assert result["months"] == set()


@pytest.mark.parametrize(
    ("text", "field", "line"),
    [
        ("", "заголовок", 1),
        ("date,temperature,humidity,pressure\n", "wind", 1),
        (HEADER + "2025-01-01,-1,50,1013\n", "wind", 2),
        (HEADER + "2025-01-01,-1,,1013,1\n", "humidity", 2),
        (HEADER + "2025-01-01,NaN,50,1013,1\n", "temperature", 2),
        (HEADER + "2025-01-01,-1,101,1013,1\n", "humidity", 2),
        (HEADER + "2025-01-01,-1,0,0,1\n", "pressure", 2),
        (HEADER + "2025-01-01,-1,50,1013,-1\n", "wind", 2),
        (HEADER + "2025-02-30,-1,50,1013,1\n", "date", 2),
        (HEADER + '2025-01-01,"unclosed\n', "CSV", 2),
        (HEADER + "2025-01-01,-1,50,1013,1,extra\n", "CSV", 2),
    ],
)
def test_input_error_includes_field_and_line(tmp_path, text, field, line):
    path = tmp_path / "bad.csv"
    path.write_text(text, encoding="utf-8")
    with pytest.raises(DataError) as error:
        load_readings(path)
    assert error.value.field == field
    assert error.value.line == line


def test_numeric_error_keeps_the_cause(tmp_path):
    path = tmp_path / "bad.csv"
    path.write_text(HEADER + "2025-01-01,abc,50,1013,11\n", encoding="utf-8")
    with pytest.raises(DataError) as error:
        load_readings(path)
    assert error.value.field == "temperature"
    assert isinstance(error.value.__cause__, ValueError)


def test_both_cli_modes_write_and_print_the_same_report(tmp_path, capsys):
    for flags in ([], ["--stream"]):
        output = tmp_path / "reports" / "summary.txt"
        assert main([str(DATA), str(output), *flags]) == 0
        assert output.read_bytes() == EXPECTED.encode("utf-8")
        assert capsys.readouterr().out == EXPECTED


def test_cli_protects_input_and_does_not_publish_partial_report(tmp_path, capsys):
    path = tmp_path / "input.csv"
    data = HEADER + "2025-01-01,2,50,1013,11\n2025-01-02,bad,50,1013,12\n"
    path.write_text(data, encoding="utf-8")
    output = tmp_path / "summary.txt"

    assert main([str(path), str(output), "--stream"]) == 1
    assert not output.exists()
    captured = capsys.readouterr()
    assert "Рядок 3" in captured.err
    assert captured.out == ""
    assert main([str(path), str(path)]) == 1
    assert path.read_text(encoding="utf-8") == data


@pytest.mark.parametrize("threshold", ["NaN", "-1", "invalid"])
def test_invalid_threshold_has_argument_exit_code(threshold):
    with pytest.raises(SystemExit) as error:
        main([str(DATA), "ignored.txt", "--threshold", threshold])
    assert error.value.code == 2


def test_quoted_comma_stays_inside_one_text_field():
    fixture = Path(__file__).resolve().parent / "fixtures" / "quoted-example.csv"
    with fixture.open(encoding="utf-8", newline="") as source:
        rows = list(csv.DictReader(source, strict=True))
    assert rows == [{"station": "A-1", "note": "Пункт спостережень, Львів"}]


def test_bad_encoding_does_not_claim_an_incorrect_line(tmp_path, capsys):
    path = tmp_path / "bad-encoding.csv"
    path.write_bytes(HEADER.encode("utf-8") + b"2025-01-01,\xff,50,1013,11\n")
    output = tmp_path / "summary.txt"
    assert main([str(path), str(output)]) == 1
    error = capsys.readouterr().err
    assert "UTF-8" in error
    assert "Рядок" not in error
    assert not output.exists()


def test_symbolic_link_loop_is_a_file_error(tmp_path, capsys):
    path = tmp_path / "loop"
    try:
        path.symlink_to(path.name)
    except (OSError, NotImplementedError):
        pytest.skip("Створення символічних посилань недоступне")
    assert main([str(DATA), str(path)]) == 1
    assert "Помилка" in capsys.readouterr().err
