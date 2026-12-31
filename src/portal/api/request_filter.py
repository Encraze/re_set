"""The two checks every request under `/api` passes before a route runs."""

import hmac
import logging

from starlette.concurrency import run_in_threadpool
from starlette.requests import Request
from starlette.types import ASGIApp, Receive, Scope, Send

from portal.api.problems import ProblemType, correlation_id, problem_response
from portal.api.sessions import SESSION_COOKIE, LiveSession, SessionStore

STATE_TOKEN_HEADER = "X-State-Token"  # noqa: S105  (a header's name)
OPEN_PATHS = frozenset(
    {"/api/health", "/api/health/ready", "/api/sign-in", "/api/sign-in/callback"}
)
READ_METHODS = frozenset({"GET", "HEAD", "OPTIONS"})

SIGNED_OUT = ProblemType("signed-out", "You are signed out.", 401)
STATE_TOKEN_INVALID = ProblemType(
    "state-token-invalid", "The portal could not confirm that this request came from it.", 403
)

_security_log = logging.getLogger("portal.security")


class RequestFilter:
    """Refuses a request with no live session, and a write the portal's own pages did not send.

    It reads the session store and the portal's origin from the application's state, as
    `sessions` and `public_origin`, and leaves the live session in the request's state.
    """

    def __init__(self, app: ASGIApp) -> None:
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        """Answer the refusal, or pass the request on."""
        if scope["type"] != "http" or not _is_guarded(scope["path"]):
            await self.app(scope, receive, send)
            return
        request = Request(scope)
        session = await _live_session(request)
        if session is None:
            await problem_response(request, SIGNED_OUT)(scope, receive, send)
            return
        if request.method not in READ_METHODS and not _is_the_portals_own(request, session):
            _security_log.warning(
                "security event: state token or origin refused on %s %r, correlation id %s",
                request.method,
                request.url.path,
                correlation_id(request),
            )
            await problem_response(request, STATE_TOKEN_INVALID)(scope, receive, send)
            return
        request.state.session = session
        await self.app(scope, receive, send)


def live_session(request: Request) -> LiveSession:
    """Return the session the filter found, for a route that depends on it."""
    session: LiveSession = request.state.session
    return session


def _is_guarded(path: str) -> bool:
    return (path == "/api" or path.startswith("/api/")) and path not in OPEN_PATHS


async def _live_session(request: Request) -> LiveSession | None:
    session_id = request.cookies.get(SESSION_COOKIE)
    if not session_id:
        return None
    store: SessionStore = request.app.state.sessions
    return await run_in_threadpool(store.resolve, session_id)


def _is_the_portals_own(request: Request, session: LiveSession) -> bool:
    token = request.headers.get(STATE_TOKEN_HEADER, "")
    # Compared as bytes: the constant-time comparison refuses text outside ASCII.
    token_matches = hmac.compare_digest(token.encode(), session.state_token.encode())
    origin_matches: bool = request.headers.get("Origin") == request.app.state.public_origin
    return token_matches and origin_matches
