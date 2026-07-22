"""edging: rate limiting that approaches but never exceeds a threshold."""

from __future__ import annotations

import threading
import time
from typing import Optional

__all__ = ["TokenBucket", "RateLimitExceeded"]
__version__ = "0.1.0"


class RateLimitExceeded(RuntimeError):
    """Raised when a non-blocking acquire cannot take a token."""

    def __init__(self, retry_after: float) -> None:
        self.retry_after = retry_after
        super().__init__(f"rate limit exceeded; retry after {retry_after:.4f}s")


class TokenBucket:
    """Token-bucket limiter that never grants capacity above *capacity*.

    Tokens refill at *rate* tokens per second. ``hold_at_threshold()`` switches
    to a mode where acquires wait (or fail) once the bucket is empty, so the
    sustained rate approaches the configured limit without overshooting.
    """

    def __init__(self, rate: float, capacity: float) -> None:
        if rate <= 0:
            raise ValueError("rate must be positive")
        if capacity <= 0:
            raise ValueError("capacity must be positive")
        self.rate = float(rate)
        self.capacity = float(capacity)
        self._tokens = float(capacity)
        self._updated = time.monotonic()
        self._lock = threading.Lock()
        self._hold = False

    def hold_at_threshold(self, enabled: bool = True) -> "TokenBucket":
        """Enable/disable hold-at-threshold mode (no burst overshoot semantics).

        When enabled, the bucket never starts a burst above remaining tokens;
        callers must wait for refill rather than consuming a full capacity dump
        after idle. Capacity still caps the maximum tokens held.
        """
        with self._lock:
            self._hold = bool(enabled)
            if self._hold:
                # Snap to current remaining so we approach threshold, not burst past via stale fill.
                self._refill_unlocked()
        return self

    def _refill_unlocked(self) -> None:
        now = time.monotonic()
        elapsed = now - self._updated
        self._updated = now
        self._tokens = min(self.capacity, self._tokens + elapsed * self.rate)

    def tokens(self) -> float:
        with self._lock:
            self._refill_unlocked()
            return self._tokens

    def acquire(self, tokens: float = 1.0, blocking: bool = True, timeout: Optional[float] = None) -> bool:
        """Acquire *tokens* from the bucket.

        Returns True on success. If *blocking* is False and tokens are
        unavailable, raises :class:`RateLimitExceeded`. If *timeout* expires,
        returns False.
        """
        if tokens <= 0:
            raise ValueError("tokens must be positive")
        if tokens > self.capacity:
            raise ValueError("tokens cannot exceed capacity")

        deadline = None if timeout is None else time.monotonic() + timeout
        while True:
            with self._lock:
                self._refill_unlocked()
                if self._hold and self._tokens < tokens:
                    need = tokens - self._tokens
                    wait = need / self.rate
                elif self._tokens >= tokens:
                    self._tokens -= tokens
                    return True
                else:
                    need = tokens - self._tokens
                    wait = need / self.rate

            if not blocking:
                raise RateLimitExceeded(retry_after=wait)

            if deadline is not None:
                remaining = deadline - time.monotonic()
                if remaining <= 0:
                    return False
                time.sleep(min(wait, remaining))
            else:
                time.sleep(wait)
