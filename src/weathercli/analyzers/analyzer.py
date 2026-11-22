"""Класс-анализатор метеоданных."""
from typing import Callable, Dict, Iterable, List
class WeatherReport:
    """Хранит данные и историю применённых преобразователей."""
    def __init__(self, data: Iterable[float]) -> None:
        self._data: List[float] = list(data)
        self._history: List[str] = []
    @property
    def data(self) -> List[float]:
        """Копия текущих данных."""
        return list(self._data)
    def __call__(self, transformer: Callable[[List[float]], List[float]]) -> "WeatherReport":
        self._data = transformer(self._data)
        self._history.append(getattr(transformer, "__name__", repr(transformer)))
        return self
    def __len__(self) -> int:
        return len(self._data)
    def __str__(self) -> str:
        shown = ", ".join(str(x) for x in self._data[:5])
        if len(self._data) > 5:
            shown += ", ..."
        return f"WeatherReport: [{shown}] (всего {len(self._data)})"
    def history(self) -> List[str]:
        """Возвращает копию списка применённых преобразователей."""
        return list(self._history)
def calculate_stats(data: List[float]) -> Dict[str, float]:
    """Возвращает сводную статистику по показаниям."""
    if not data:
        return {"count": 0}
    return {
        "count": len(data),
        "min": min(data),
        "max": max(data),
        "mean": sum(data) / len(data),
        "unique": len(set(data)),
    }