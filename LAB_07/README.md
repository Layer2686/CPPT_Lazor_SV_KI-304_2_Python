# LAB_07 · Метеостанція

Варіант 18. У цій роботі вимірювання представлятимуть об’єкти
`WeatherReading`, `DailyReading` і `StormReading`. Основний звіт матиме
той самий формат, що й у LAB_06.

## Базова модель

`WeatherReading` зберігає дату, температуру в °C, вологість у відсотках,
тиск у гПа та швидкість вітру в м/с. Конструктор перевіряє всі початкові
значення. Вологість має бути від 0 до 100 включно, тиск додатний, а вітер
невід’ємний. Усі числові значення мають бути скінченними. Присвоєння
`reading.wind = 12.5` викликає setter. Хибне значення дає `ValueError`,
а хибний тип — `TypeError`. В обох випадках попередня швидкість зберігається.

Команди з каталогу `LAB_07` в активованому Python-оточенні.

```bash
python -m pip install -e ".[dev]"
python -m pytest
python -m ruff check .
python -m ruff format --check .
python -m build
python ../.github/scripts/check_wheel.py
```

## Контрольний приклад

Для обох лабораторних використовуємо [спільний CSV](../LAB_06/data/input.csv).
У ньому шість вимірювань, три з яких проходять відбір `wind > 10.5`.
Повний [очікуваний звіт](tests/fixtures/lab06-summary.txt) зафіксований
за версією LAB_06 `v0.1.0` у UTF-8 з переносами LF.

Щоб відтворити контрольний звіт, виконай команди з кореня репозиторію
в Python 3.12 із встановленим пакетом LAB_06. За потреби спочатку виконай
`python -m pip install -e "./LAB_06[dev]"` в активованому venv.

```bash
python -m kzp_lab06.cli LAB_06/data/input.csv LAB_06/reports/check-lab07.txt
python -c "from pathlib import Path; assert Path('LAB_06/reports/check-lab07.txt').read_bytes() == Path('LAB_07/tests/fixtures/lab06-summary.txt').read_bytes()"
```

Перевірка порівнює всі байти, включно із завершальним переносом рядка.
Після реалізації CLI лабораторної №7 той самий файл буде еталоном для її
основного звіту.
