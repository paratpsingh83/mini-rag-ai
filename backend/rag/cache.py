import time
from typing import Any

class SimpleCache:
    """
    Simple in-memory cache with TTL.
    Stores {key: (timestamp, value)}.
    """

    def __init__(self, ttl_seconds: int = 300):
        self.ttl = ttl_seconds
        self.store: dict[str, tuple[float, Any]] = {}

    def get(self, key: str):
        """Return cached value if fresh, else None."""
        entry = self.store.get(key)
        if not entry:
            return None
        ts, val = entry
        if time.time() - ts > self.ttl:
            try:
                del self.store[key]
            except KeyError:
                pass
            return None
        return val

    def set(self, key: str, value: Any):
        """Cache a value with current timestamp."""
        self.store[key] = (time.time(), value)

    def clear(self):
        """Clear entire cache."""
        self.store.clear()

    def __len__(self):
        return len(self.store)
