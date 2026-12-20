"""Декораторы: логирование, подсчёт вызовов, повтор при ошибке."""
import functools
import logging
from typing import Any, Callable
logger = logging.getLogger(__name__)
def log_calls(func: Callable[..., Any]) -> Callable[..., Any]:
    """Печатает аргументы и результат каждого вызова."""
    @functools.wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        if kwargs:
            logger.debug(f"[LOG] Вызов '{func.__name__}' с аргументами {args} и {kwargs}")
        else:
            logger.debug(f"[LOG] Вызов '{func.__name__}' с аргументами {args}")
        result = func(*args, **kwargs)
        logger.debug(f"[LOG] Результат: {result}")
        return result
    return wrapper
def count_calls(func: Callable[..., Any]) -> Callable[..., Any]:
    """Считает вызовы в атрибуте call_count."""
    @functools.wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        wrapper.call_count += 1
        return func(*args, **kwargs)
    wrapper.call_count = 0
    return wrapper
def retry(times: int = 3) -> Callable[[Callable[..., Any]], Callable[..., Any]]:
    """Повторяет вызов до times раз, пробрасывает последнее исключение."""
    if times < 1:
        raise ValueError("times должно быть не меньше 1")
    def decorator(func: Callable[..., Any]) -> Callable[..., Any]:
        @functools.wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            last_exception = None
            for _ in range(times):
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    last_exception = e
            raise last_exception
        return wrapper
    return decorator