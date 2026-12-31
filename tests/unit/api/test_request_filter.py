"""The request filter's two checks, and the problem responses every error becomes."""

import logging
from collections.abc import Iterator

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from pydantic import BaseModel
from tests.factories.sessions import SESSION_ID, STATE_TOKEN, FakeSessionStore

from portal.api.problems import install_problem_responses
from portal.api.request_filter import RequestFilter

ORIGIN = "https://portal.example.test"
COOKIE = {"Cookie": f"__Host-portal-session={SESSION_ID}"}
WRITE = COOKIE | {"X-State-Token": STATE_TOKEN, "Origin": ORIGIN}
WRITE_METHODS = ["POST", "PUT", "PATCH", "DELETE"]
OPEN_PATHS = ["/api/health", "/api/health/ready", "/api/sign-in", "/api/sign-in/callback"]


class Amount(BaseModel):
    amount: int


@pytest.fixture
def sessions() -> FakeSessionStore:
    return FakeSessionStore()


@pytest.fixture
def ran() -> list[str]:
    """The methods of the requests that reached the probe route."""
    return []


@pytest.fixture
def client(sessions: FakeSessionStore, ran: list[str]) -> Iterator[TestClient]:
    """An application of probe routes behind the real filter and error handler."""
    app = FastAPI()
    app.state.sessions = sessions
    app.state.public_origin = ORIGIN
    app.add_middleware(RequestFilter)
    install_problem_responses(app)

    def answer() -> dict[str, str]:
        return {"status": "ok"}

    for path in [*OPEN_PATHS, "/api/healthy", "/api/sign-in/other", "/outside"]:
        app.add_api_route(path, answer)

    def probe(method: str) -> None:
        def route() -> None:
            ran.append(method)

        app.add_api_route("/api/probe", route, methods=[method])

    for method in ["GET", *WRITE_METHODS]:
        probe(method)

    @app.post("/api/amounts")
    def take(body: Amount) -> None: ...

    @app.get("/api/broken")
    def broken() -> None:
        raise RuntimeError("SELECT hidden FROM inside")

    with TestClient(app) as test_client:
        yield test_client


@pytest.mark.parametrize("headers", [{}, {"Cookie": "__Host-portal-session=unknown"}])
@pytest.mark.parametrize("method", ["GET", *WRITE_METHODS])
def test_a_request_with_no_live_session_is_signed_out(
    client: TestClient, ran: list[str], method: str, headers: dict[str, str]
) -> None:
    response = client.request(method, "/api/probe", headers=headers | {"X-Request-ID": "request-1"})

    assert response.status_code == 401
    assert response.headers["content-type"] == "application/problem+json"
    body = response.json()
    assert body.pop("title")
    assert body == {"type": "signed-out", "status": 401, "correlationId": "request-1"}
    assert ran == []


def test_a_read_with_a_live_session_needs_no_state_token(
    client: TestClient, ran: list[str]
) -> None:
    response = client.get("/api/probe", headers=COOKIE)

    assert response.status_code == 200
    assert ran == ["GET"]


@pytest.mark.parametrize("method", WRITE_METHODS)
def test_a_write_with_the_token_from_the_portal_runs(
    client: TestClient, ran: list[str], method: str
) -> None:
    response = client.request(method, "/api/probe", headers=WRITE)

    assert response.status_code == 200
    assert ran == [method]


@pytest.mark.parametrize("method", WRITE_METHODS)
@pytest.mark.parametrize(
    ("header", "value"),
    [
        ("X-State-Token", None),
        ("X-State-Token", b""),
        ("X-State-Token", b"another-token"),
        ("X-State-Token", b"\xe9\xff"),
        ("Origin", None),
        ("Origin", b"null"),
        ("Origin", b"https://evil.example.test"),
        ("Origin", b"http://portal.example.test"),
        ("Origin", b"https://portal.example.test.evil.test"),
    ],
)
def test_a_write_without_the_token_or_from_elsewhere_is_refused(
    client: TestClient,
    ran: list[str],
    caplog: pytest.LogCaptureFixture,
    method: str,
    header: str,
    value: bytes | None,
) -> None:
    headers: dict[str, str | bytes] = {**WRITE, "X-Request-ID": "request-2"}
    del headers[header]
    if value is not None:
        headers[header] = value

    response = client.request(method, "/api/probe", headers=headers)  # type: ignore[arg-type]

    assert response.status_code == 403
    assert response.headers["content-type"] == "application/problem+json"
    body = response.json()
    assert body.pop("title")
    assert body == {"type": "state-token-invalid", "status": 403, "correlationId": "request-2"}
    assert ran == []
    [event] = [record for record in caplog.records if record.name == "portal.security"]
    assert "request-2" in event.getMessage()
    for secret in (STATE_TOKEN, SESSION_ID, "another-token", "test-subject"):
        assert secret not in caplog.text


def test_a_refused_write_is_refused_before_its_body_is_read(client: TestClient) -> None:
    response = client.post("/api/amounts", headers=COOKIE, content=b"{not json")

    assert response.status_code == 403


@pytest.mark.parametrize("path", [*OPEN_PATHS, "/outside"])
def test_the_filter_does_not_run_on_open_paths(
    client: TestClient, sessions: FakeSessionStore, path: str
) -> None:
    response = client.get(path, headers=COOKIE)

    assert response.status_code == 200
    assert sessions.resolved == []


@pytest.mark.parametrize("path", ["/api/healthy", "/api/sign-in/other", "/api/nothing-here"])
def test_a_path_that_only_resembles_an_open_one_needs_a_session(
    client: TestClient, path: str
) -> None:
    assert client.get(path).status_code == 401


@pytest.mark.parametrize("sent", [None, "two words", "x" * 129])
def test_a_correlation_id_is_generated_where_no_usable_one_arrives(
    client: TestClient, sent: str | None
) -> None:
    headers = {} if sent is None else {"X-Request-ID": sent}

    first = client.get("/api/probe", headers=headers).json()["correlationId"]
    second = client.get("/api/probe", headers=headers).json()["correlationId"]

    assert first
    assert first != sent
    assert first != second


@pytest.mark.parametrize("where", ["route", "session store"])
def test_an_unexpected_error_is_logged_once_and_reveals_nothing(
    client: TestClient,
    sessions: FakeSessionStore,
    caplog: pytest.LogCaptureFixture,
    where: str,
) -> None:
    if where == "session store":
        sessions.failure = RuntimeError("SELECT hidden FROM inside")

    response = client.get("/api/broken", headers=COOKIE | {"X-Request-ID": "request-3"})

    assert response.status_code == 500
    assert response.headers["content-type"] == "application/problem+json"
    body = response.json()
    assert "hidden" not in body.pop("title")
    assert body == {"type": "unexpected-error", "status": 500, "correlationId": "request-3"}
    [record] = [record for record in caplog.records if record.levelno >= logging.ERROR]
    assert "request-3" in record.getMessage()
    assert record.exc_info


def test_an_unknown_path_is_a_problem_response(client: TestClient) -> None:
    response = client.get("/api/nothing-here", headers=COOKIE | {"X-Request-ID": "request-4"})

    assert response.status_code == 404
    body = response.json()
    assert body.pop("title")
    assert body == {"type": "not-found", "status": 404, "correlationId": "request-4"}


def test_a_validation_problem_names_the_fields_and_not_the_values(client: TestClient) -> None:
    response = client.post("/api/amounts", headers=WRITE, json={"amount": "secret-value"})

    assert response.status_code == 422
    assert response.headers["content-type"] == "application/problem+json"
    body = response.json()
    assert body["type"] == "invalid-request"
    assert body["correlationId"]
    [error] = body["errors"]
    assert error["field"] == "amount"
    assert error["message"]
    assert "secret-value" not in response.text
