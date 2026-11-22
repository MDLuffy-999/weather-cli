"""Класс-конвейер преобразователей."""
from typing import Callable, Iterable, Iterator, List, Optional
Transformer = Callable[[List[float]], List[float]]
StepCallback = Callable[[int, str, List[float]], None]
class WeatherPipeline:
    """Последовательно применяет преобразователи к данным."""
    def __init__(
            self,
            transformers: Iterable[Transformer], 
            verbose: bool = True,
            on_step: Optional[StepCallback] = None,
    ) -> None:
        self._transformers: List[Transformer] = list(transformers)
        self._verbose = verbose
        self._on_step = on_step
    def process(self, data: List[float]) -> List[float]:
        """Применяет преобразователи по порядку и возвращает результат."""
        current = data
        for step, transformer in enumerate(self._transformers, start=1):
            current = transformer(current)
            name = getattr(transformer, "__name__", repr(transformer))
            if self._verbose:
                print(f"Шаг {step}: {name}->{current}")
            if self._on_step is not None:
                self._on_step(step, name, current)
        return current
    def __len__(self) -> int:
        return len(self._transformers)
    def __iter__(self) -> Iterator[Transformer]:
        return iter(self._transformers)