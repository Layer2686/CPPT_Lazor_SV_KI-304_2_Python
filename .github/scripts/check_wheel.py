"""Перевірити встановлений wheel поза вихідним деревом."""

import os
import subprocess
import sys
import tempfile
import tomllib
from pathlib import Path


def main() -> None:
    """Встановити wheel і перевірити пакет та його точки входу."""
    with Path("pyproject.toml").open("rb") as source:
        project = tomllib.load(source)["project"]

    wheels = list(Path("dist").resolve().glob("*.whl"))
    if len(wheels) != 1:
        raise SystemExit(f"Очікувався один wheel у dist/, знайдено {len(wheels)}")
    (wheel,) = wheels
    ((script, entry_point),) = project["scripts"].items()
    module, _ = entry_point.split(":")
    sample = Path("data/input.csv").resolve(strict=True)
    with tempfile.TemporaryDirectory() as directory:
        environment = Path(directory)
        subprocess.run([sys.executable, "-m", "venv", environment], check=True)
        bin_dir = environment / ("Scripts" if os.name == "nt" else "bin")
        python = bin_dir / ("python.exe" if os.name == "nt" else "python")
        subprocess.run(
            [python, "-m", "pip", "install", "--no-deps", wheel],
            cwd=environment,
            check=True,
        )
        command = bin_dir / (f"{script}.exe" if os.name == "nt" else script)
        invalid = environment / "invalid.csv"
        invalid.write_text("wrong,header\n", encoding="utf-8")
        expected_report = None
        for index, invocation in enumerate(([python, "-m", module], [command])):
            result = subprocess.run(
                [*invocation, "--version"],
                cwd=environment,
                capture_output=True,
                text=True,
                check=True,
            )
            if result.stdout.strip() != project["version"]:
                raise SystemExit(f"Неочікувана версія: {result.stdout!r}")

            result = subprocess.run(
                invocation, cwd=environment, capture_output=True, check=False
            )
            if result.returncode != 2:
                raise SystemExit(f"Очікувався код 2, отримано {result.returncode}")

            output = environment / f"report-{index}.txt"
            subprocess.run([*invocation, sample, output], cwd=environment, check=True)
            content = output.read_bytes()
            if not content.strip() or b"\r" in content or not content.endswith(b"\n"):
                raise SystemExit("Звіт має бути непорожнім текстом із переносами LF")
            content.decode("utf-8")
            if expected_report is not None and content != expected_report:
                raise SystemExit("Різні точки входу сформували різні звіти")
            expected_report = content
            if module == "kzp_lab06.cli":
                streamed = environment / f"stream-{index}.txt"
                subprocess.run(
                    [*invocation, sample, streamed, "--stream"],
                    cwd=environment,
                    check=True,
                )
                if streamed.read_bytes() != content:
                    raise SystemExit("Потоковий звіт відрізняється від базового")
            if module == "kzp_lab07.cli":
                danger = environment / f"danger-{index}.txt"
                subprocess.run(
                    [*invocation, sample, danger, "--danger"],
                    cwd=environment,
                    check=True,
                )
                expected = "Небезпечні дні (індекс ≥ 20):\n  2025-02-02: 32.26\n"
                if danger.read_bytes() != content + expected.encode("utf-8"):
                    raise SystemExit("Некоректний звіт про небезпечні дні")

            bad_output = environment / f"bad-report-{index}.txt"
            result = subprocess.run(
                [*invocation, invalid, bad_output],
                cwd=environment,
                capture_output=True,
                check=False,
            )
            if result.returncode != 1 or not result.stderr or bad_output.exists():
                raise SystemExit("Хибні дані мають дати код 1 без створення звіту")


if __name__ == "__main__":
    main()
