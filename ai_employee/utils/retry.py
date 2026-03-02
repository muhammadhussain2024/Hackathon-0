"""Retry decorator with exponential backoff and logging.

Used across watchers and action layers to gracefully handle transient errors.
"""

import functools
import time
import logging
from typing import Callable, Type, Tuple, Any

logger = logging.getLogger(__name__)


def retry(
    exceptions: Tuple[Type[BaseException], ...] = (Exception,),
    max_attempts: int = 3,
    initial_delay: float = 1.0,
    backoff_factor: float = 2.0,
):
    """Decorator that retries a function up to ``max_attempts`` times.

    :param exceptions: tuple of exception types to catch
    :param max_attempts: maximum number of attempts
    :param initial_delay: delay before first retry (seconds)
    :param backoff_factor: multiplier for each subsequent backoff
    """

    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            delay = initial_delay
            attempt = 1
            while True:
                try:
                    return func(*args, **kwargs)
                except exceptions as exc:
                    if attempt >= max_attempts:
                        logger.error("Function %s failed after %s attempts", func.__name__, attempt, exc_info=True)
                        raise
                    logger.warning(
                        "Transient error in %s: %s -- retrying in %.1fs (attempt %s/%s)",
                        func.__name__, exc, delay, attempt, max_attempts,
                    )
                    time.sleep(delay)
                    delay *= backoff_factor
                    attempt += 1
        return wrapper

    return decorator
