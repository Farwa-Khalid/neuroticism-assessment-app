"""
Usage limits, so strangers with the public link cannot use up the Gemini
quota. Counts are kept in memory (like the sessions): a restart resets them.

Each limit can be changed in backend/.env without editing this file.
"""

import os
import threading
import time
from collections import defaultdict, deque


class RateLimiter:
    """Allow at most `limit` events per key within `window_seconds`."""

    def __init__(self, limit, window_seconds):
        self.limit = limit
        self.window = window_seconds
        self.hits = defaultdict(deque)   # key -> times of recent events
        self.lock = threading.Lock()     # several requests can arrive at once

    def allow(self, key):
        now = time.time()

        with self.lock:
            recent = self.hits[key]

            # Forget events older than the window ("sliding window").
            while recent and now - recent[0] >= self.window:
                recent.popleft()

            if len(recent) >= self.limit:
                return False

            recent.append(now)
            return True


HOUR = 60 * 60
DAY = 24 * HOUR

new_sessions = RateLimiter(int(os.getenv("LIMIT_SESSIONS_PER_HOUR", "5")), HOUR)
visitor_messages = RateLimiter(int(os.getenv("LIMIT_MESSAGES_PER_HOUR", "60")), HOUR)
all_messages = RateLimiter(int(os.getenv("LIMIT_MESSAGES_PER_DAY", "300")), DAY)


def visitor_id(request):
    """
    Who is asking. Behind a tunnel (ngrok or Cloudflare) every request comes
    from the tunnel container, so the real address is in X-Forwarded-For.
    The tunnel ADDS the visitor's address at the END of that header. Anything
    before it was sent by the visitor and could be fake, so take the last one.
    """

    forwarded = request.headers.get("x-forwarded-for", "")
    hosts = [host.strip() for host in forwarded.split(",") if host.strip()]

    if hosts:
        return hosts[-1]

    return request.client.host if request.client else "unknown"
