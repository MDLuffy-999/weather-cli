"""Точка входа weather-cli: консольная обработка показаний метеостанции."""
import argparse
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))
from weathercli import WeatherPipeline, WeatherReport
from weathercli.analyzers import calculate_stats
from weathercli.factories import (
    create_celsius_to_fahrenheit,
    create_pressure_normalizer,
    create_rainfall_filter,
)
def parse_args() -> argparse.Namespace:
    """Разбирает аргументы командной строки."""
    parser = argparse.ArgumentParser(
        description="Обработка показаний метеостанции.",
        epilog=(
            "Прмеры: \n"
            " python main.py -i data/input.txt -m process --min-rainfall 5 -v\n"
            " python main.py -i data/input.txt -m analyze --to-fahrenheit\n"
            " python main.py -i data/input.txt -m stats"
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("-i", "--input", required=True,
                        help="путь к входному файлу (по числу в строке)")
    parser.add_argument("-o", "--output", default="data/output.txt",
                        help="путь к выходному файлу (по умолчанию data/output.txt)")
    parser.add_argument("-m", "--mode", choices=["process", "analyze", "stats"],
                        default="process", help="режим работы (по умолчанию process)")
    parser.add_argument("-v", "--verbose", action="store_true",
                        help="подробный вывод шагов обработки")
    parser.add_argument("--min-rainfall", type=float, default=None,
                        help="оставить осадки не меньше N мм")
    parser.add_argument("--pressure-reference", type=float, default=None,
                        help="вычесть опорное давление из значений")
    parser.add_argument("--to-fahrenheit", action="store_true",
                        help="перевести значения из Цельсия в Фаренгейты")
    return parser.parse_args()
def load_data(path: Path) -> list:
    """Читает числа из файла, по одному в строке."""
    text = path.read_text(encoding="utf-8")
    return [float(line) for line in text.splitlines() if line.strip()]
def save_data(path: Path, data: list) -> None:
    """Записывает числа в файл, по одному в строке."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(str(x) for x in data) + "\n", encoding="utf-8")
def build_transformers(args: argparse.Namespace) -> list:
    """Собирает список преобразователей из фабрик по аргументам."""
    transformers=[]
    if args.min_rainfall is not None:
        transformers.append(create_rainfall_filter(args.min_rainfall))
    if args.pressure_reference is not None:
        transformers.append(create_pressure_normalizer(args.pressure_reference))
    if args.to_fahrenheit:
        transformers.append(create_celsius_to_fahrenheit())
    return transformers
def mode_process(data: list, args: argparse.Namespace) -> list:
    """Прогоняет данные через конвейер."""
    transformers = build_transformers(args)
    if not transformers:
        print("Предупреждение: фильтры не заданы, данные возвращены без изменений")
        return data
    return WeatherPipeline(transformers, verbose=args.verbose).process(data)
def mode_analyze(data: list, args: argparse.Namespace) -> list:
    """Применяет преобразователи через анализатор, показывает историю."""
    report = WeatherReport(data)
    for transformer in build_transformers(args):
        report(transformer)
    print("История операций:", report.history())
    print("Размер данных:", len(report))
    if args.verbose:
        print(report)
    return report.data
def mode_stats(data: list, args: argparse.Namespace) -> list:
    """Выводит сводную статистику."""
    for name, value in calculate_stats(data).items():
        print(f"{name}: {value}")
def main() -> int:
    """Связывает все части и возвращает код выхода."""
    args = parse_args()
    data = load_data(Path(args.input))
    if args.verbose:
        print(f"Загружено значений: {len(data)}")
    if args.mode == "stats":
        mode_stats(data, args)
        return 0
    handlers = {"process": mode_process, "analyze": mode_analyze}
    result = handlers[args.mode](data, args)
    save_data(Path(args.output), result)
    print(f"Результат сохранён: {args.output}")
    return 0
if __name__ == "__main__":
    sys.exit(main())