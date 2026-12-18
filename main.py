"""Точка входа weather-cli: консольная обработка показаний метеостанции."""
import argparse
import sys
import logging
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
from weathercli.logger import LOGGER_NAME, setup_logging
LOG_PATH = ROOT / "data" / "app.log"
EXIT_OK = 0
EXIT_INPUT_ERROR = 1
EXIT_WRITE_ERROR = 2
EXIT_FORMAT_ERROR = 3
logger = logging.getLogger(LOGGER_NAME)
class DataFormatError(Exception):
    """Входной файл имеет неверный формат."""
def fail(message: str, code: int) -> int:
    """Логирует ошибку и возвращает код выхода."""
    logger.error(message)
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
def mode_process(data: List[float], args: argparse.Namespace) -> List[float]:
    """Прогоняет данные через конвейер."""
    transformers = build_transformers(args)
    if not transformers:
        logger.warning("Фильтры не заданы, данные возвращены без изменений")
        return data
    return WeatherPipeline(transformers).process(data)
def mode_analyze(data: List[float], argse: argparse.Namespace) -> List[float]:
    """Применяет преобразователи через анализатор, показывает историю."""
    report = WeatherReport(data)
    for transformer in build_transformers(args):
        report(transformer)
        logging.debug(f"Применён {report.history()[-1]}, значений после: {len(report)}")
    print("История операций:", report.history())
    print("Размер данных:", len(report))
    logging.debug(str(report))
    return report.data
def mode_stats(data: List[float]) -> None:
    """Выводит сводную статистику."""
    for name, value in calculate_stats(data).items():
        print(f"{name}: {value}")
    logger.debug("Статистика рассчитана")
def main() -> int:
    """Связывает все части и возвращает код выхода."""
    args = parse_args()
    setup_logging(LOG_PATH, args.verbose)
    logger.info(f"Запуск weather-cli v{__version__}")
    logger.debug(f"Аргументы: {vars(args)}")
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
    logger.info(f"Загружен файл: {input_path} ({len(data)} значений)")
    if not data:
        logger.warning(f"Входной файл пустой")
    if args.mode == "stats":
        mode_stats(data)
        logging.info("Завершение работы")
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
    logger.info(f"Результат сохранён: {output_path} ({len(result)} значений)")
    logger.info("INFO", "Завершение работы")
    return EXIT_OK
if __name__ == "__main__":
    sys.exit(main())