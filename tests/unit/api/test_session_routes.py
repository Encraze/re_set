"""`GET /api/session` on the portal's application, with the session store faked."""

from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient
from tests.factories.sessions import SESSION_ID, STATE_TOKEN, FakeSessionStore

from portal.config import ConfigError, Settings
from portal.main import app


@pytest.fixture(autouse=True)
def sessions() -> Iterator[FakeSessionStore]:
    # Not monkeypatch: undoing it deletes the attribute of a Starlette state.
    real, app.state.sessions = app.state.sessions, FakeSessionStore()
    yield app.state.sessions
    app.state.sessions = real


def test_a_live_session_reads_its_state_token(client: TestClient) -> None:
    response = client.get("/api/session", headers={"Cookie": f"__Host-portal-session={SESSION_ID}"})

    assert response.status_code == 200
    assert response.json() == {"stateToken": STATE_TOKEN}
    assert response.headers["cache-control"] == "no-store"


def test_no_live_session_is_signed_out(client: TestClient) -> None:
    response = client.get("/api/session")

    assert response.status_code == 401
    assert response.headers["content-type"] == "application/problem+json"
    assert response.json()["type"] == "signed-out"
    assert response.json()["correlationId"]


def test_health_answers_without_a_session(client: TestClient, sessions: FakeSessionStore) -> None:
    assert client.get("/api/health").status_code == 200
    assert sessions.resolved == []


def test_the_document_describes_the_contract() -> None:
    operation = app.openapi()["paths"]["/api/session"]["get"]

    assert operation["operationId"] == "getSession"
    assert set(operation["responses"]) == {"200", "401", "500"}
    assert set(operation["responses"]["401"]["content"]) == {"application/problem+json"}


@pytest.mark.parametrize(
    ("public_url", "origin"),
    [
        (None, "http://localhost"),
        ("https://Portal.example.test/", "https://portal.example.test"),
        ("https://portal.example.test:443", "https://portal.example.test"),
        ("http://localhost:8080", "http://localhost:8080"),
    ],
)
def test_the_public_origin_is_written_as_a_browser_sends_it(
    monkeypatch: pytest.MonkeyPatch, public_url: str | None, origin: str
) -> None:
    monkeypatch.delenv("PORTAL_PUBLIC_URL", raising=False)
    if public_url is not None:
        monkeypatch.setenv("PORTAL_PUBLIC_URL", public_url)

    assert Settings.from_env().public_origin() == origin


@pytest.mark.parametrize("public_url", ["", "portal.example.test", "ftp://a.test", "http://a:x"])
def test_a_malformed_public_url_is_a_configuration_error(
    monkeypatch: pytest.MonkeyPatch, public_url: str
) -> None:
    monkeypatch.setenv("PORTAL_PUBLIC_URL", public_url)

    with pytest.raises(ConfigError):
        Settings.from_env().public_origin()
