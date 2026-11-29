![Python](https://img.shields.io/badge/python-3.9%2B-blue)
![License](https://img.shields.io/badge/license-MIT-green)
Репозиторий: https://github.com/<твой-ник>/weather-cli

## Вариант ЛР 8 и предметная область

Вариант **Closure_4**. Предметная область: показания метеостанции
(осадки, давление, температура). Тип данных на входе: `list[float]`.

## Формат входных данных

Формат `.txt` (по одному числу в строке), потому что данные представляют собой
плоский список чисел без дополнительных полей.

Пример `data/input.txt`:

```
12.5
0.0
7.3
3.1
15.8
```

## Структура проекта

```
weather-cli/
├── README.md
├── LICENSE
├── requirements.txt
├── .gitignore
├── main.py
├── data/
│   └── input.txt
├── src/weathercli/
│   ├── __init__.py
│   ├── factories/      # фабрики-замыкания (Задание 1)
│   ├── decorators/     # декораторы (Задание 2)
│   ├── analyzers/      # WeatherReport, calculate_stats (Задание 3)
│   └── pipeline/       # WeatherPipeline (Задание 4)
├── tests/
└── examples/
    └── demo_usage.sh
```

## Установка и требования

Python 3.9 или новее. Внешних зависимостей нет.

```bash
git clone https://github.com/<твой-ник>/weather-cli.git
cd weather-cli
```

## Примеры запуска

```bash
python main.py --help
python main.py -i data/input.txt -m process --min-rainfall 5 -v
python main.py -i data/input.txt -m process --min-rainfall 5 --pressure-reference 10 --to-fahrenheit
python main.py -i data/input.txt -m analyze --to-fahrenheit
python main.py -i data/input.txt -m stats
```

## Аргументы CLI

| Аргумент | Короткий | Тип | По умолчанию | Описание |
|---|---|---|---|---|
| `--input` | `-i` | str | обязательный | путь к входному файлу |
| `--output` | `-o` | str | `data/output.txt` | путь к выходному файлу |
| `--mode` | `-m` | process / analyze / stats | `process` | режим работы |
| `--verbose` | `-v` | флаг | выключен | подробный вывод шагов |
| `--min-rainfall` | | float | нет | оставить осадки не меньше N мм |
| `--pressure-reference` | | float | нет | вычесть опорное давление |
| `--to-fahrenheit` | | флаг | выключен | перевести из Цельсия в Фаренгейты |

Режим `stats` показывает: количество значений, минимум, максимум, среднее,
число уникальных значений.

Коды выхода: 0 успех, 1 ошибка чтения (нет файла, папка, нет прав),
2 ошибка записи, 3 неверный формат файла.

## Запуск тестов

```bash
python -m unittest discover -s tests -t . -v
```

## Автор

Мазунин Роман, группа ИТ-4