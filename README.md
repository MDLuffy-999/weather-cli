![Python](https://img.shields.io/badge/python-3.9%2B-blue)
![License](https://img.shields.io/badge/license-MIT-green)
Репозиторий: https://github.com/MDLuffy-999/weather-cli

## weather-cli
Консольная утилита для обработки показаний метеостанции: фильтрует осадки, нормализует давление, переводит температуру в Фаренгейты и считает сводную статистику. 
Построена на коде лабораторной работы № 8 (фабрики-замыкания, декораторы, класс-анализатор, класс-конвейер).

## Вариант ЛР 8 и предметная область
Вариант **Closure_4**. Предметная область: показания метеостанции
(осадки, давление, температура). Тип данных на входе: `list[float]`.

## Формат входных данных
Использован формат .txt: показания метеостанции это обычный список чисел list[float], 
поэтому структура JSON не нужна, а файл удобно читать и править вручную.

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
```
weather-cli/
├── README.md
├── REPORT_DEBUGGING.md
├── REPORT_PROFILING.md
├── LICENSE
├── requirements.txt
├── .gitignore
├── main.py
├── data/
│   └── input.txt
├── debug/
│   └── buggy_closure_4.py      # исправленный «багнутый» скрипт
├── src/weathercli/
│   ├── __init__.py
│   ├── logger.py               # настройка логирования
│   ├── factories/
│   ├── decorators/
│   ├── analyzers/
│   └── pipeline/
├── tests/
└── examples/
    └── demo_usage.sh
```
```

## Установка и требования
Python 3.9 или новее. Внешних зависимостей нет.

```bash
git clone https://github.com/MDLuffy-999/weather-cli.git
cd weather-cli
```

## Примеры запуска
```bash
python main.py --help
python main.py -i data/input.txt -m process --min-rainfall 5 -v
python main.py -i data/input.txt -m process --min-rainfall 5 --pressure-reference 10 --to-fahrenheit
python main.py -i data/input.txt -m analyze --to-fahrenheit
python main.py -i data/input.txt -m stats
python main.py -i data/input.txt -m process --min-rainfall 5 -v
```

## Аргументы CLI
| Аргумент | Короткий | Тип | По умолчанию | Описание |
|---|---|---|---|---|
| `--input` | `-i` | str | обязательный | путь к входному файлу |
| `--output` | `-o` | str | `data/output.txt` | путь к выходному файлу |
| `--mode` | `-m` | process / analyze / stats | `process` | режим работы |
| `--verbose` | `-v` | флаг | выключен | уровень DEBUG в консоли (подробные сообщения) |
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

## История Git
* c49e8d1 test: fix test imports and closure independence check
* bbef73f docs: add README with usage examples and argument reference
*   ac683b3 merge: feature/cli into main
|\  
| * dc2156e docs: add usage examples script
| * 438636c feat: implement file IO with pathlib and error handling
| * dbeddf2 feat: add step callback to WeatherPipeline for logging
| * c2fed13 chore: add sample input data
| * 3523b57 feat: add CLI interface with argparse
| * 4bbb264 feat: add calculate_stats for stats mode
|/  
*   2837797 merge: feature/refactoring into main
|\  
| * 1cf731e test: add smoke tests for factories and pipeline
| * 4242ec4 refactor: split LR8 code into modular package
|/  
* f2638c1 chore: initialize project with gitignore and license

## Результаты тестов
test_call_updates_data_and_history (tests.test_analyzers.TestWeatherReport.test_call_updates_data_and_history) ... ok
test_len_and_str (tests.test_analyzers.TestWeatherReport.test_len_and_str) ... ok
test_count_calls (tests.test_decorators.TestDecorators.test_count_calls) ... ok
test_log_calls_keeps_name_and_result (tests.test_decorators.TestDecorators.test_log_calls_keeps_name_and_result) ... [LOG] Вызов 'add' с аргументами (1, 2)
[LOG] Результат: 3
ok
test_retry_raises_last_error (tests.test_decorators.TestDecorators.test_retry_raises_last_error) ... ok
test_retry_succeeds (tests.test_decorators.TestDecorators.test_retry_succeeds) ... ok
test_celsius_to_fahrenheit (tests.test_factories.TestFactories.test_celsius_to_fahrenheit) ... ok
test_empty_input (tests.test_factories.TestFactories.test_empty_input) ... ok
test_independent_closures (tests.test_factories.TestFactories.test_independent_closures) ... ok
test_pipeline_order (tests.test_factories.TestFactories.test_pipeline_order) ... ok
test_rainfall_filter (tests.test_factories.TestFactories.test_rainfall_filter) ... ok
test_len_and_iter (tests.test_pipeline.TestWeatherPipeline.test_len_and_iter) ... ok
test_on_step_called_for_each_transformer (tests.test_pipeline.TestWeatherPipeline.test_on_step_called_for_each_transformer) ... ok
test_process (tests.test_pipeline.TestWeatherPipeline.test_process) ... ok

----------------------------------------------------------------------
Ran 14 tests in 0.001s

OK

## Негативные сценарии
| Сценарий | Команда | Сообщение | Код выхода |
|---|---|---|---|
|Успех|python main.py -i data/input.txt -o data/output.txt --min-rainfall 5|Результат сохранён|0|
|Нет файла|python main.py -i missing.txt|Ошибка: Файл не найден: missing.txt|1|
|Папка вместо файла|python main.py -i data/|Ошибка: Указана папка, а не файл: data|1|
|Пустой файл|python main.py -i data/empty.txt|Предупреждение: входной файл пустой|0|
|Неверный формат|python main.py -i data/broken.txt|Ошибка: Неверный формат файла data\broken.txt: строка 1: 'abc' не является числом|3|
|Нет прав на запись|python main.py -i data/input.txt -o data/readonly.txt --min-rainfall 5|Ошибка: Нет прав на запись: data\readonly.txt|2|

## Пример data/app.log
[2026-11-29 14:50:26] [INFO] Запуск weather-cli v1.0.0
[2026-11-29 14:50:26] [INFO] Аргументы: {'input': 'data/input.txt', 'output': 'data/output.txt', 'mode': 'process', 'verbose': False, 'min_rainfall': 5.0, 'pressure_reference': None, 'to_fahrenheit': True}
[2026-11-29 14:50:26] [INFO] Загружен файл: data\input.txt (5 значений)
[2026-11-29 14:50:26] [INFO] Применём шаг 1: rainfall_filter(min_mm=5.0), значений после: 3
[2026-11-29 14:50:26] [INFO] Применём шаг 2: celsius_to_fahrenheit, значений после: 3
[2026-11-29 14:50:26] [INFO] Результат сохранён: data\output.txt (3 значений)
[2026-11-29 14:50:26] [INFO] Завершение работы

## Логирование
Логирование выполнено через модуль `logging` (настройка в
`src/weathercli/logger.py`, функция `setup_logging(log_file, verbose)`).
Сообщения пишутся **одновременно** в консоль и в файл `data/app.log`
(режим дозаписи). Формат строки: `[YYYY-MM-DD HH:MM:SS] [УРОВЕНЬ] сообщение`.

| Уровень | Что записывается |
|---|---|
| DEBUG | аргументы запуска, каждый шаг конвейера (имя и объём данных после него), вызовы декораторов |
| INFO | запуск программы, загрузка файла, сохранение результата, завершение |
| WARNING | пустой входной файл, не заданы фильтры |
| ERROR | файл не найден, неверный формат, нет прав на запись |

Флаг `--verbose` (`-v`) переключает уровень консоли: без него видны INFO,
WARNING и ERROR, с ним ещё и DEBUG. В файл `data/app.log` всегда пишутся все
уровни. Служебные сообщения идут в поток ошибок (stderr), а результат
(история операций, статистика) выводится в обычный поток (stdout).

```bash
python main.py -i data/input.txt --min-rainfall 5          # INFO и выше
python main.py -i data/input.txt --min-rainfall 5 -v       # плюс DEBUG
tail -n 20 data/app.log                                    # просмотр журнала
```

Пример журнала:

```
[2026-12-20 16:38:01] [INFO] Запуск weather-cli v1.0.0
[2026-12-20 16:38:01] [DEBUG] Шаг 1: rainfall_filter(min_mm=5.0), значений после: 3
[2026-12-20 16:38:01] [INFO] Результат сохранён: data/output.txt (3 значений)
```

## Отладка
Отладка выполнялась в VS Code (расширение Python):

1. Поставить точку останова: `F9` на строке или клик слева от номера строки.
2. Запустить отладку: `F5` (Debug Python File).
3. Идти по коду: `F10` (шаг через строку), `F11` (зайти в функцию),
   `Shift+F11` (выйти из функции), `F5` (до следующей точки), `Shift+F5` (стоп).
4. Значения смотреть в панелях Variables и Watch.

Запасной вариант: отладчик `pdb` (`import pdb; pdb.set_trace()`).

Багнутый скрипт для варианта Closure_4 лежит в `debug/buggy_closure_4.py`
(исправленная версия). Запуск: `python debug/buggy_closure_4.py`.
Найденные баги и способ их поиска: [REPORT_DEBUGGING.md](REPORT_DEBUGGING.md).

## Профилирование
Профилирование выполнялось на файле из 200 000 значений.

```bash
# тестовый файл (не хранится в репозитории)
python -c "import random; print('\n'.join(str(round(random.uniform(0, 30), 2)) for _ in range(200000)))" > data/big.txt

# cProfile: сводка по функциям
python -m cProfile -s cumulative main.py -i data/big.txt --mode process --min-rainfall 5

# cProfile: сохранить профиль и вывести топ-10 по собственному времени
python -m cProfile -o profile_process.prof main.py -i data/big.txt --mode process --min-rainfall 5
python -c "import pstats; pstats.Stats('profile_process.prof').strip_dirs().sort_stats('tottime').print_stats(10)"

# timeit: время работы фильтра осадков на 100 000 значений
PYTHONPATH=src python -m timeit -s "from weathercli.factories import create_rainfall_filter; f = create_rainfall_filter(5); data = [float(i % 30) for i in range(100000)]" "f(data)"

# сравнение режимов
time python main.py -i data/big.txt --mode process --min-rainfall 5
time python main.py -i data/big.txt --mode stats
```

Файлы профилирования (`*.prof`, `*.out`, `profile_*.txt`) исключены через
`.gitignore`. Результаты и рекомендации: [REPORT_PROFILING.md](REPORT_PROFILING.md).

## Автор
Мазунин Роман, группа ИТ-4