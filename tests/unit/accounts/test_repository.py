"""Inserting and reading a profile, and the redraw of a colliding member id."""

from collections.abc import Iterator
from typing import Any, cast

import pytest
from sqlalchemy.orm import Session

from portal.accounts import repository
from portal.accounts.models import MemberIdExhaustedError

TAKEN = "M-TAKEN000"
FREE = "M-FREE0000"


def draws(monkeypatch: pytest.MonkeyPatch, *ids: str) -> None:
    remaining: Iterator[str] = iter(ids)
    monkeypatch.setattr(repository, "new_member_id", lambda: next(remaining))


def test_a_new_subject_gets_an_incomplete_profile(
    session: Any, monkeypatch: pytest.MonkeyPatch
) -> None:
    draws(monkeypatch, FREE)

    profile = repository.ensure_profile(cast(Session, session), "subject-a")

    assert (profile.member_id, profile.display_name, profile.complete) == (FREE, None, False)
    assert "ON CONFLICT DO NOTHING" in session.statements[0]


def test_an_existing_subject_keeps_its_profile_unchanged(
    session: Any, monkeypatch: pytest.MonkeyPatch
) -> None:
    session.add_profile("subject-a", TAKEN, "Ada")
    draws(monkeypatch, FREE)

    profile = repository.ensure_profile(cast(Session, session), "subject-a")

    assert (profile.member_id, profile.display_name, profile.complete) == (TAKEN, "Ada", True)
    assert [row.member_id for row in session.rows.values()] == [TAKEN]
    assert session.drawn == [FREE]


@pytest.mark.parametrize("collisions", [1, 5])
def test_a_colliding_member_id_is_drawn_again_up_to_five_times(
    session: Any, monkeypatch: pytest.MonkeyPatch, collisions: int
) -> None:
    session.add_profile("subject-a", TAKEN)
    draws(monkeypatch, *[TAKEN] * collisions, FREE)

    profile = repository.ensure_profile(cast(Session, session), "subject-b")

    assert profile.member_id == FREE
    assert session.drawn == [TAKEN] * collisions + [FREE]


def test_a_collision_after_the_fifth_redraw_is_a_typed_error_without_the_subject(
    session: Any, monkeypatch: pytest.MonkeyPatch
) -> None:
    session.add_profile("subject-a", TAKEN)
    draws(monkeypatch, *[TAKEN] * 6, FREE)

    with pytest.raises(MemberIdExhaustedError) as raised:
        repository.ensure_profile(cast(Session, session), "subject-secret")

    assert len(session.drawn) == 6
    assert "subject-secret" not in str(raised.value)
    assert "subject-secret" not in session.rows


def test_finding_an_unknown_subject_answers_none(session: Any) -> None:
    assert repository.find_profile(cast(Session, session), "nobody") is None
