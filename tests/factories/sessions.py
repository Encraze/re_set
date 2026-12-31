"""A stand-in for the session store, so the API block's filter runs without a database."""

from portal.api.sessions import LiveSession, SessionStore

SESSION_ID = "test-session-id"
STATE_TOKEN = "test-state-token"  # noqa: S105  (a made-up value)


class FakeSessionStore(SessionStore):
    """Knows one live session, and records every session id it is asked to resolve."""

    def __init__(self) -> None:
        self.resolved: list[str] = []
        self.failure: Exception | None = None

    def resolve(self, session_id: str) -> LiveSession | None:
        self.resolved.append(session_id)
        if self.failure:
            raise self.failure
        if session_id != SESSION_ID:
            return None
        return LiveSession(subject="test-subject", state_token=STATE_TOKEN)
