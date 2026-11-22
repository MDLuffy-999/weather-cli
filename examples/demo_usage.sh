#!/usr/bin/env bash
# Примеры запуска weather-cli (из корня проекта)
python main.py --help
# Режим process: фильтр осадков, подробный вывод
python main.py -i data/input.txt -m process --min-rainfall 5 -v
# Режим process: несколько преобразователей
python main.py -i data/input.txt -m process --min-rainfall 5 --pressure-reference 10 --to-fahrenheit
# Режим analyze: история операция
python main.py -i data/input.txt -m analyze --to-fahrenheit
# Режим stats: сводная статистика
python main.py -i data/input.txt -m stats
