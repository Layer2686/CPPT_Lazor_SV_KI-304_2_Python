# Кросплатформенні засоби програмування — Метеостанція · Python

Варіант 18 · Лазор С. В. · КІ-304, підгрупа 2.

| Робота | Реалізація | Версія | Документація |
| --- | --- | --- | --- |
| [LAB_06](LAB_06) | Читання CSV, температурна статистика й потоковий режим `--stream` | [0.1.0](https://github.com/Layer2686/CPPT_Lazor_SV_KI-304_2_Python/tree/v0.1.0) | [Запуск №6](LAB_06/README.md) |
| [LAB_07](LAB_07) | Звичайні й штормові вимірювання, температурна статистика й аналіз `--danger` | [0.2.0](https://github.com/Layer2686/CPPT_Lazor_SV_KI-304_2_Python/tree/v0.2.0) | [Запуск №7](LAB_07/README.md) |

Обидві програми читають вимірювання метеостанції з CSV. За замовчуванням
відбирають записи зі швидкістю вітру строго понад 10.5 м/с. Для вибірки
рахують кількість записів, мінімальну та максимальну температуру й середню
температуру за кожен місяць. Звіт друкується в терміналі та записується у
файл UTF-8.

LAB_06 опрацьовує записи як словники. Прапорець `--stream` дає змогу
читати вимірювання по одному зі збереженням того самого результату.
LAB_07 створює об’єкти звичайних і штормових вимірювань. Прапорець
`--danger` додає небезпечні дні за індексом, що враховує вітер і тиск.
На спільному CSV основні звіти обох лабораторних збігаються побайтово.

## Отримання проєкту

Потрібні Git і Python 3.11 або новіший. У GitHub Actions використовується
Python 3.12.

```sh
git clone https://github.com/Layer2686/CPPT_Lazor_SV_KI-304_2_Python.git
cd CPPT_Lazor_SV_KI-304_2_Python
```

## Встановлення та збірка

Усі команди нижче виконуються **з кореня репозиторію**. Кожна лабораторна
має окремий пакет. Команди встановлюють обидва пакети в спільне
віртуальне середовище `.venv-labs` разом із залежностями для перевірок.

### Linux і macOS

```sh
python3 -m venv .venv-labs
.venv-labs/bin/python -m pip install -e "./LAB_06[dev]" -e "./LAB_07[dev]"
.venv-labs/bin/python -m pytest LAB_06/tests
.venv-labs/bin/python -m pytest LAB_07/tests
.venv-labs/bin/python -m ruff check LAB_06 LAB_07
.venv-labs/bin/python -m ruff format --check LAB_06 LAB_07
.venv-labs/bin/python -m build LAB_06
.venv-labs/bin/python -m build LAB_07
```

### Windows PowerShell

```powershell
python -m venv .venv-labs
.\.venv-labs\Scripts\python.exe -m pip install -e "./LAB_06[dev]" -e "./LAB_07[dev]"
.\.venv-labs\Scripts\python.exe -m pytest LAB_06/tests
.\.venv-labs\Scripts\python.exe -m pytest LAB_07/tests
.\.venv-labs\Scripts\python.exe -m ruff check LAB_06 LAB_07
.\.venv-labs\Scripts\python.exe -m ruff format --check LAB_06 LAB_07
.\.venv-labs\Scripts\python.exe -m build LAB_06
.\.venv-labs\Scripts\python.exe -m build LAB_07
```

Збірка створює окремі wheel-файли в `LAB_06/dist/` і `LAB_07/dist/`.
GitHub Actions також встановлює їх у чистих середовищах і перевіряє
успішний та помилковий запуск CLI.

## Запуск

**Linux і macOS**

```sh
.venv-labs/bin/python -m kzp_lab06.cli LAB_06/data/input.csv LAB_06/reports/summary.txt
.venv-labs/bin/python -m kzp_lab07.cli LAB_07/data/input.csv LAB_07/reports/danger.txt --danger
.venv-labs/bin/python -m kzp_lab07.cli --help
.venv-labs/bin/python -m kzp_lab07.cli --version
```

**Windows PowerShell**

```powershell
.\.venv-labs\Scripts\python.exe -m kzp_lab06.cli LAB_06/data/input.csv LAB_06/reports/summary.txt
.\.venv-labs\Scripts\python.exe -m kzp_lab07.cli LAB_07/data/input.csv LAB_07/reports/danger.txt --danger
.\.venv-labs\Scripts\python.exe -m kzp_lab07.cli --help
.\.venv-labs\Scripts\python.exe -m kzp_lab07.cli --version
```

`--help` і `--version` доступні в обох лабораторних. Для потокового
запуску додайте `--stream` до команди LAB_06. Для звичайного
температурного звіту LAB_07 приберіть `--danger`. В обох програмах
`--threshold 12` змінює поріг вітру для температурної вибірки. Каталоги
для звітів створюються автоматично.

На демонстраційному CSV LAB_06 відбирає три записи. На своєму
демонстраційному CSV LAB_07 відбирає чотири й показує один небезпечний день
`2025-02-02` з індексом `32.26`.

## Формат вхідного файла

[Приклад для LAB_06](LAB_06/data/input.csv) і
[приклад для LAB_07](LAB_07/data/input.csv) мають однаковий формат.
CSV читається в UTF-8. Перший рядок містить обов’язковий заголовок,
поля розділено комами. Десятковий роздільник — крапка.

```csv
date,temperature,humidity,pressure,wind
2025-02-02,3.0,100,990.4,15
```

| Поле | Одиниця | Допустиме значення |
| --- | --- | --- |
| `date` | — | Календарна дата `YYYY-MM-DD` |
| `temperature` | °C | Скінченне число, може бути від’ємним |
| `humidity` | % | Від 0 до 100 включно |
| `pressure` | гПа | Скінченне число більше за 0 |
| `wind` | м/с | Скінченне число від 0 |

Файл лише із заголовком дає порожній підсумок. Хибний рядок зупиняє
обробку з повідомленням про помилку й кодом завершення `1`. Помилка
аргументів дає код `2`.

## Матеріали

- [План лабораторних](PLAN.md).
- [CI тега LAB_06 та wheel-артефакти](https://github.com/Layer2686/CPPT_Lazor_SV_KI-304_2_Python/actions/runs/46454032695).
- [CI тега LAB_07 та wheel-артефакти](https://github.com/Layer2686/CPPT_Lazor_SV_KI-304_2_Python/actions/runs/46488090014).
