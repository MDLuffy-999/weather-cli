"""Фабрики-замыкания (Задание 1 ЛР 8)."""
from .transformers import (
    create_celsius_to_fahrenheit,
    create_pipeline,
    create_pressure_normalizer,
    create_rainfall_filter,
)
__all__=[
    "create_celsius_to_fahrenheit",
    "create_pipeline",
    "create_pressure_normalizer",
    "create_rainfall_filter",
]