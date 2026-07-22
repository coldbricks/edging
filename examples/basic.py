from edging import TokenBucket, RateLimitExceeded

bucket = TokenBucket(rate=5.0, capacity=5.0).hold_at_threshold(True)
assert bucket.acquire(1.0) is True
assert bucket.tokens() < 5.0

# Drain remaining capacity, then fail closed without blocking
hit = None
for _ in range(20):
    try:
        bucket.acquire(1.0, blocking=False)
    except RateLimitExceeded as e:
        hit = e
        break
assert hit is not None and hit.retry_after > 0
print("edging ok", hit.retry_after)
