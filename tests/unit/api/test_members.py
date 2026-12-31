"""`GET /api/members/me` on the portal's application, with Accounts and the session store faked."""

from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient
from tests.factories.sessions import SESSION_ID, FakeSessionStore

from portal import accounts
from portal.accounts import Profile
from portal.main import app

SIGNED_IN = {"Cookie": f"__Host-portal-session={SESSION_ID}"}


@pytest.fixture(autouse=True)
def sessions() -> Iterator[None]:
    # Not monkeypatch: undoing it deletes the attribute of a Starlette state.
    real, app.state.sessions = app.state.sessions, FakeSessionStore()
    yield
    app.state.sessions = real


@pytest.fixture
def members(monkeypatch: pytest.MonkeyPatch) -> dict[str, Profile]:
    """The profiles Accounts' public `read_member` knows, by the provider's subject."""
    profiles: dict[str, Profile] = {}
    monkeypatch.setattr(accounts, "read_member", lambda subject: profiles[subject])
    return profiles


@pytest.mark.parametrize(
    ("display_name", "answered"), [("Мария Петрова", "Мария Петрова"), (None, "")]
)
def test_the_signed_in_member_reads_their_name_and_id(
    client: TestClient, members: dict[str, Profile], display_name: str | None, answered: str
) -> None:
    """AC-1: the display name, empty until the member sets one, and the member id, never stored."""
    members["test-subject"] = Profile(member_id="M-7Q4K9X2B", display_name=display_name)

    response = client.get("/api/members/me", headers=SIGNED_IN)

    assert response.status_code == 200
    assert response.json() == {"displayName": answered, "memberId": "M-7Q4K9X2B"}
    assert response.headers["cache-control"] == "no-store"


def test_no_live_session_reads_no_member_and_the_contract_says_so(client: TestClient) -> None:
    """AC-2, the API's half: 401 `signed-out`, which the operation documents."""
    response = client.get("/api/members/me")

    assert response.status_code == 401
    assert response.json()["type"] == "signed-out"
    operation = app.openapi()["paths"].get("/api/members/me", {}).get("get", {})
    assert operation.get("operationId") == "getCurrentMember"
    assert set(operation["responses"]) == {"200", "401", "500"}
