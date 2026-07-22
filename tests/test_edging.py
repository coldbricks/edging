"""Tests for edging."""

from __future__ import annotations

import pytest

from edging import RateLimitExceeded, TokenBucket, __version__


def test_version() -> None:
    assert __version__ == "0.1.0"


def test_acquire_and_hold_at_threshold() -> None:
    bucket = TokenBucket(rate=5.0, capacity=5.0).hold_at_threshold(True)
    assert bucket.acquire(1.0) is True
    assert bucket.tokens() < 5.0


def test_nonblocking_exceed_raises_retry_after() -> None:
    bucket = TokenBucket(rate=5.0, capacity=5.0).hold_at_threshold(True)
    hit: RateLimitExceeded | None = None
    for _ in range(20):
        try:
            bucket.acquire(1.0, blocking=False)
        except RateLimitExceeded as e:
            hit = e
            break
    assert hit is not None
    assert hit.retry_after > 0


def test_invalid_rate() -> None:
    with pytest.raises(ValueError):
        TokenBucket(rate=0, capacity=1)


def test_tokens_cannot_exceed_capacity() -> None:
    bucket = TokenBucket(rate=1.0, capacity=2.0)
    with pytest.raises(ValueError):
        bucket.acquire(3.0)


def test_full_capacity_acquire() -> None:
    bucket = TokenBucket(rate=10.0, capacity=3.0)
    assert bucket.acquire(3.0) is True
    with pytest.raises(RateLimitExceeded):
        bucket.acquire(1.0, blocking=False)
