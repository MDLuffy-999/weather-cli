"""Точка входа weather-cli: консольная обработка показаний метеостанции."""
import argparse
import sys
from datetime import datetime
from pathlib import Path
from typing import List
ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))
from weathercli import WeatherPipeline, WeatherReport, __version__
from weathercli.analyzers import calculate_stats
from weathercli.factories import (
    create_celsius_to_fahrenheit,
    create_pressure_normalizer,
    create_rainfall_filter,
)
LOG_PATH = ROOT / "data" / "app.log"
EXIT_OK = 0
EXIT_INPUT_ERROR = 1
EXIT_WRITE_ERROR = 2
EXIT_FORMAT_ERROR = 3
class DataFormatError(Exception):
    """Входной файл имеет неверный формат."""
def write_log(level: str, message: str) -> None:
    """Дописывает строку в журнал: [дата время] [УРОВЕНЬ] сообщение."""
    stamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    try:
        LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
        with LOG_PATH.open("a", encoding="utf-8") as log_file:
            log_file.write(f"[{stamp}] [{level}] {message}\n")
    except OSError as error:
        print(f"Не удалось записать журнал: {error}", file=sys.stderr)
def fail(message: str, code: int) -> int:
    """Выводит ошибку, пишет её в журнал и возвращает код выхода."""
    print(f"Ошибка: {message}", file=sys.stderr)
    write_log("ERROR", message)
    return code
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
def load_data(path: Path) -> List[float]:
    """Читает числа из файла, по одному в строке.
    Бросает FileNotFoundError, IsADirectoryError, PermissionError
    и DataFormatError.
    """
    if not path.exists():
        raise FileNotFoundError(f"Файл не найден: {path}")
    if path.is_dir():
        raise IsADirectoryError(f"Указана папка, а не файл: {path}")
    try:
        text = path.read_text(encoding="utf-8")
    except UnicodeDecodeError as error:
        raise DataFormatError("файл не в кодировке UTF-8") from error
    values: List[float]=[]
    for number, line in enumerate(text.splitlines(), start=1):
        line = line.strip()
        if not line:
            continue
        try:
            values.append(float(line))
        except ValueError as error:
            raise DataFormatError(
                f"строка {number}: '{line}' не является числом"
            ) from error
    return values
def save_data(path: Path, data: List[float]) -> None:
    """Записывает числа в файл, по одному в строке."""
    path.parent.mkdir(parents=True, exist_ok=True)
    content = "".join(f"{value}\n" for value in data)
    path.write_text(content, encoding="utf-8")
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
def log_step(step: int, name: str, result: List[float]) -> None:
    """Пишет в журнал применённый шаг конвейера и объём данных после него."""
    write_log("INFO", f"Применём шаг {step}: {name}, значений после: {len(result)}")
def mode_process(data: List[float], args: argparse.Namespace) -> List[float]:
    """Прогоняет данные через конвейер."""
    transformers = build_transformers(args)
    if not transformers:
        print("Предупреждение: фильтры не заданы, данные возвращены без изменений")
        write_log("WARNING", "Фильтры не заданы, данные без изменений")
        return data
    pipeline = WeatherPipeline(transformers, verbose=args.verbose, on_step=log_step)
    return pipeline.process(data)
def mode_analyze(data: List[float], args: argparse.Namespace) -> List[float]:
    """Применяет преобразователи через анализатор, показывает историю."""
    report = WeatherReport(data)
    for transformer in build_transformers(args):
        report(transformer)
        write_log("INFO", f"Применён {report.history()[-1]}, "
                          f"значений после: {len(report)}")
    print("История операций:", report.history())
    print("Размер данных:", len(report))
    if args.verbose:
        print(report)
    return report.data
def mode_stats(data: List[float]) -> None:
    """Выводит сводную статистику."""
    for name, value in calculate_stats(data).items():
        print(f"{name}: {value}")
    write_log("INFO", "Статистика рассчитана")
def main() -> int:
    """Связывает все части и возвращает код выхода."""
    args = parse_args()
    write_log("INFO", f"Запуск weather-cli v{__version__}")
    write_log("INFO", f"Аргументы: {vars(args)}")
    input_path = Path(args.input)
    output_path = Path(args.output)
    try:
        data = load_data(input_path)
    except (FileNotFoundError, IsADirectoryError) as error:
        return fail(str(error), EXIT_INPUT_ERROR)
    except PermissionError:
        return fail(f"Нет прав на чтение файла: {input_path}", EXIT_INPUT_ERROR)
    except DataFormatError as error:
        return fail(f"Неверный формат файла {input_path}: {error}",
                    EXIT_FORMAT_ERROR)
    except OSError as error:
        return fail(f"Не удалось прочитать файл {input_path}: {error}",
                    EXIT_INPUT_ERROR)
    write_log("INFO", f"Загружен файл: {input_path} ({len(data)} значений)")
    if args.verbose:
        print(f"Загружено значений: {len(data)}")
    if not data:
        print("Предупреждение: входной файл пустой")
        write_log("WARNING", f"Входной файл пустой: {input_path}")
    if args.mode == "stats":
        mode_stats(data)
        write_log("INFO", "Завершение работы")
        return EXIT_OK
    handlers = {"process": mode_process, "analyze": mode_analyze}
    result = handlers[args.mode](data, args)
    try:
        save_data(output_path, result)
    except PermissionError:
        return fail(f"Нет прав на запись: {output_path}", EXIT_WRITE_ERROR)
    except OSError as error:
        return fail(f"Не удалось записать файл {output_path}: {error}",
                    EXIT_WRITE_ERROR)
    write_log("INFO", f"Результат сохранён: {output_path} ({len(result)} значений)")
    print(f"Результат сохранён: {output_path}")
    write_log("INFO", "Завершение работы")
    return EXIT_OK
if __name__ == "__main__":
    sys.exit(main())