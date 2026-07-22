# edging

[![PyPI](https://img.shields.io/pypi/v/edging.svg)](https://pypi.org/project/edging/)
[![Python Versions](https://img.shields.io/pypi/pyversions/edging.svg)](https://pypi.org/project/edging/)
[![CI](https://github.com/coldbricks/edging/actions/workflows/ci.yml/badge.svg)](https://github.com/coldbricks/edging/actions)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

Rate limiting that approaches but never exceeds a threshold. Classic token-bucket limiter with optional `hold_at_threshold()` mode for steady approach without burst overshoot.

## Install

```bash
pip install edging
```

## Quickstart

```python
from edging import TokenBucket, RateLimitExceeded

bucket = TokenBucket(rate=5.0, capacity=5.0).hold_at_threshold(True)
assert bucket.acquire(1.0) is True
assert bucket.tokens() < 5.0

hit = None
for _ in range(20):
    try:
        bucket.acquire(1.0, blocking=False)
    except RateLimitExceeded as e:
        hit = e
        break
assert hit is not None and hit.retry_after > 0
```

## Why this exists

- Cap throughput without silent overshoot past capacity
- Non-blocking acquire raises `RateLimitExceeded` with `retry_after`
- Thread-safe token accounting

## API

| Symbol | Description |
|--------|-------------|
| `TokenBucket(rate, capacity)` | Token-bucket limiter |
| `hold_at_threshold(enabled)` | Steady approach mode; chainable |
| `acquire(...)` | Take tokens; blocking or raise |
| `RateLimitExceeded` | Non-blocking failure with `.retry_after` |

## Related packages

Part of the coldbricks micro-library suite (small, typed, zero-dependency helpers):

| Package | Role |
|---------|------|
| [`buzzkill`](https://github.com/coldbricks/buzzkill) | Guaranteed shutdown callbacks |
| [`aftercare`](https://github.com/coldbricks/aftercare) | Reverse-order teardown |
| [`fluffer`](https://github.com/coldbricks/fluffer) | Startup pre-warm |
| **edging** | Token-bucket rate limit |
| [`readback`](https://github.com/coldbricks/readback) | Echo-confirmation validation |
| [`hearback`](https://github.com/coldbricks/hearback) | Output re-validation decorator |
| [`agecheck`](https://github.com/coldbricks/agecheck) | Timezone-correct age thresholds |
| [`transponder`](https://github.com/coldbricks/transponder) | State broadcast on change |

## Development

```bash
pip install -e ".[dev]"
pytest -q
ruff check .
mypy src
```

## Roadmap

This is an early **0.1.0** release (Alpha) with active development planned:

- Async acquire APIs
- Shared / distributed backends
- Adaptive threshold policies

## License

MIT © Coldbricks — coldbricks@gmail.com
