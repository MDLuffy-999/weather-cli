"""Класс-конвейер преобразователей."""
from typing import Callable, Iterable, Iterator, List
Transformer = Callable[[List[float]], List[float]]
class WeatherPipeline:
    """Последовательно применяет преобразователи к данным."""
    def __init__(self, transformers: Iterable[Transformer], verbose: bool = True) -> None:
        self._transformers: List[Transformer] = list(transformers)
        self._verbose = verbose
    def process(self, data: List[float]) -> List[float]:
        current = data
        for step, transformer in enumerate(self._transformers, start=1):
            current = transformer(current)
            if self._verbose:
                name = getattr(transformer, "__name__", repr(transformer))
                print(f"Шаг {step}: {name}->{current}")
        return current
    def __len__(self) -> int:
        return len(self._transformers)
    def __iter__(self) -> Iterator[Transformer]:
        return iter(self._transformers)