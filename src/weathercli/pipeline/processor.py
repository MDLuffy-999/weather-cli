"""Класс-конвейер преобразователей."""
import logging
from typing import Callable, Iterable, Iterator, List, Optional
logger = logging.getLogger(__name__)
Transformer = Callable[[List[float]], List[float]]
class WeatherPipeline:
    """Последовательно применяет преобразователи к данным."""
    def __init__(self, transformers: Iterable[Transformer]) -> None:
        self._transformers: List[Transformer] = list(transformers)
    def process(self, data: List[float]) -> List[float]:
        """Применяет преобразователи по порядку и возвращает результат."""
        current = data
        for step, transformer in enumerate(self._transformers, start=1):
            current = transformer(current)
            name = getattr(transformer, "__name__", repr(transformer))
            logger.debug(f"Шаг {step}: {name}, значений после: {len(current)}, данные: {current}")
        return current
    def __len__(self) -> int:
        return len(self._transformers)
    def __iter__(self) -> Iterator[Transformer]:
        return iter(self._transformers)