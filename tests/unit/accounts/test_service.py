"""Accounts' public interface: one transaction a use case, and no identity value in an error."""

import traceback
from typing import Any

import pytest
from sqlalchemy.exc import OperationalError

from portal import accounts
from portal.accounts import service


@pytest.fixture(autouse=True)
def fake_database(session: Any, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(service, "engine", lambda: None)
    monkeypatch.setattr(service, "Session", lambda bind: session)


def test_ensuring_returns_the_member_in_one_transaction(session: Any) -> None:
    first = accounts.ensure_profile("subject-a")
    second = accounts.ensure_profile("subject-a")

    assert first == second
    assert session.transactions == ["committed", "committed"]


def test_reading_a_member_without_a_display_name(session: Any) -> None:
    session.add_profile("subject-a", "M-00000000")

    member = accounts.read_member("subject-a")

    assert (member.display_name, member.member_id, member.complete) == (None, "M-00000000", False)


def test_reading_a_subject_without_a_profile_is_a_typed_error_without_the_subject() -> None:
    with pytest.raises(accounts.MemberNotFoundError) as raised:
        accounts.read_member("subject-secret")

    assert "subject-secret" not in str(raised.value)


@pytest.mark.parametrize("operation", [accounts.ensure_profile, accounts.read_member])
def test_a_database_error_does_not_carry_the_subject(session: Any, operation: Any) -> None:
    # A variable, so the formatted traceback's source lines cannot hold the value themselves.
    subject = "subject-secret"
    session.failure = OperationalError("SELECT", {"subject": subject}, Exception("lost"))

    with pytest.raises(accounts.ProfileStoreError) as raised:
        operation(subject)

    assert subject not in "".join(traceback.format_exception(raised.value))
    assert "OperationalError" in str(raised.value)
    assert session.transactions == ["rolled back"]
