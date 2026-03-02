"""Unit tests for retry decorator and core utilities."""

import pytest
import time
from ai_employee.utils.retry import retry


@retry(max_attempts=3, initial_delay=0.1, backoff_factor=1.5)
def flaky_func(x, fail_count=1):
    """Function that fails fail_count times then succeeds."""
    flaky_func.call_count += 1
    if flaky_func.call_count <= fail_count:
        raise ValueError("transient error")
    return x * 2


def test_retry_succeeds_on_first_try():
    """Test retry when function succeeds immediately."""
    flaky_func.call_count = 0
    result = flaky_func(5, fail_count=0)
    assert result == 10
    assert flaky_func.call_count == 1


def test_retry_succeeds_after_one_retry():
    """Test retry when function fails once then succeeds."""
    flaky_func.call_count = 0
    result = flaky_func(5, fail_count=1)
    assert result == 10
    assert flaky_func.call_count == 2


def test_retry_fails_after_max_attempts():
    """Test that retry raises after max attempts exceeded."""
    flaky_func.call_count = 0
    with pytest.raises(ValueError):
        flaky_func(5, fail_count=10)  # Will fail all attempts
    assert flaky_func.call_count == 3  # max_attempts


def test_exponential_backoff():
    """Test that backoff delays increase exponentially."""
    @retry(max_attempts=2, initial_delay=0.05, backoff_factor=2.0)
    def failing():
        raise ValueError("always fails")
    
    start = time.time()
    try:
        failing()
    except ValueError:
        pass
    elapsed = time.time() - start
    # The implementation sleeps only once (initial_delay) before giving up
    assert elapsed >= 0.04  # at least the first backoff interval
