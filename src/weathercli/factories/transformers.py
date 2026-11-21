"""Фабрики-замыкания для обработки метеоданных."""
from typing import Callable, Iterable, List
Transformer = Callable[[List[float]], List[float]]
def create_celsius_to_fahrenheit() -> Transformer:
    """Возвращает преобразователь градусов Цельсия в Фаренгейты."""
    def transformer(data: List[float]) -> List[float]:
        return [c * 9 / 5 + 32 for c in data]
    transformer.__name__ = "celsius_to_fahrenheit"
    return transformer
def create_rainfall_filter(min_mm: float) -> Transformer:
    """Возвращает фильтр, оставляющий осадки не меньше min_mm."""
    def transformer(data: List[float]) -> List[float]:
        return [mm for mm in data if mm >= min_mm]
    transformer.__name__ = f"rainfall_filter(min_mm={min_mm})"
    return transformer
def create_pressure_normalizer(reference: float) -> Transformer:
    """Возвращает преобразователь, вычитающий reference из давления."""
    def transformer(data: List[float]) -> List[float]:
        return [p - reference for p in data]
    transformer.__name__ = f"pressure_normalizer(reference={reference})"
    return transformer
def create_pipeline(transformers: Iterable[Transformer]) -> Transformer:
    """Склеивает преобразователи в один, применяя их слева направо."""
    funcs = list(transformers)
    def transformer(data: List[float]) -> List[float]:
        result = data
        for func in funcs:
            result = func(result)
        return result
    transformer.__name__ = "pipeline(" + "->".join(f.__name__ for f in funcs) + ")"
    return transformer