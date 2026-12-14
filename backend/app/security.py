from collections import OrderedDict, deque
from threading import Lock
from time import monotonic

from fastapi import HTTPException, Request

# Single-process limit. Use a shared gateway for multiple workers.
_attempts = OrderedDict()
_lock = Lock()


def limit_auth(request: Request):
    key = request.client.host if request.client else "unknown"
    with _lock:
        now = monotonic()
        hits = _attempts.pop(key, deque())
        _attempts[key] = hits
        if len(_attempts) > 10000:
            _attempts.popitem(last=False)
        while hits and hits[0] <= now - 60:
            hits.popleft()
        if len(hits) >= 10:
            raise HTTPException(429, "Too many attempts. Try again in a minute.",
                                headers={"Retry-After": "60"})
        hits.append(now)
