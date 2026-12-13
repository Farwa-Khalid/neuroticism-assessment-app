"""
In-memory conversation sessions.

Purpose: each visitor gets their own session, holding their own RAG
conversation state. Sessions never share state. They are removed when the
visitor ends them or after they have been idle for a while.

Limits of this design: sessions live in the memory of one server process. If
the server restarts, they are lost. The app must run as a single worker.

Used by: routes.py
"""

import secrets
import threading
import time
from dataclasses import dataclass, field

DEFAULT_TTL_SECONDS = 60 * 60   # a session is removed after 1 hour of silence
DEFAULT_MAX_SESSIONS = 100      # protects the server's memory


class SessionNotFound(KeyError):
    """The session does not exist, has expired, or was deleted."""


class TooManySessions(RuntimeError):
    """The server is holding as many sessions as it allows."""


@dataclass
class Session:
    session_id: str
    state: dict
    created_at: float
    last_active: float
    transcript: list = field(default_factory=list)
    turns: int = 0
    finished: bool = False
    # True while the engine has paused the assessment for safety. The
    # session stays open so the person can continue after the pause.
    safety_pause: bool = False
    # True when the person chose to stop while paused. No score is shown.
    ended_in_pause: bool = False
    # Topics with evidence after the last turn, so a page that lost its
    # connection mid-turn can catch up from GET /api/sessions/{id}.
    constructs_with_evidence: int = 0
    reason: str = None
    # Held while a message is being processed, so one session never runs
    # two messages at the same time.
    lock: threading.Lock = field(default_factory=threading.Lock)


class SessionStore:
    def __init__(self, ttl_seconds=DEFAULT_TTL_SECONDS, max_sessions=DEFAULT_MAX_SESSIONS):
        self.ttl_seconds = ttl_seconds
        self.max_sessions = max_sessions
        self._clock = time.monotonic
        self._sessions = {}
        self._guard = threading.Lock()

    def _purge_expired(self):
        now = self._clock()
        expired = [
            key for key, session in self._sessions.items()
            if now - session.last_active > self.ttl_seconds
        ]
        for key in expired:
            del self._sessions[key]

    def create(self, state, first_question):
        with self._guard:
            self._purge_expired()

            if len(self._sessions) >= self.max_sessions:
                raise TooManySessions("The server is busy. Please try again later.")

            now = self._clock()
            session = Session(
                session_id=secrets.token_urlsafe(16),
                state=state,
                created_at=now,
                last_active=now,
                transcript=[{"role": "bot", "text": first_question}],
            )
            self._sessions[session.session_id] = session
            return session

    def get(self, session_id):
        with self._guard:
            self._purge_expired()
            session = self._sessions.get(session_id)

            if session is None:
                raise SessionNotFound(session_id)

            session.last_active = self._clock()
            return session

    def delete(self, session_id):
        with self._guard:
            return self._sessions.pop(session_id, None) is not None

    def count(self):
        with self._guard:
            self._purge_expired()
            return len(self._sessions)


store = SessionStore()
