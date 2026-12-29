"""Profiles against PostgreSQL: unique member ids and one profile for one subject."""

import importlib.util
import re
import threading
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor, TimeoutError
from pathlib import Path
from typing import Any

import pytest
from alembic.migration import MigrationContext
from alembic.operations import Operations
from sqlalchemy import Connection, Engine, inspect, text
from sqlalchemy.orm import Session

from portal import accounts
from portal.accounts import member_id, repository

REVISION = Path(__file__).parents[3] / "migrations/versions/0003_create_accounts_schema.py"

NewSubject = Callable[[], str]


def rows_of(database: Engine, subject: str) -> list[Any]:
    query = text("SELECT * FROM accounts.profile WHERE subject = :subject")
    with database.connect() as connection:
        return list(connection.execute(query, {"subject": subject}).mappings())


def test_two_subjects_get_different_member_ids(new_subject: NewSubject) -> None:
    first = accounts.ensure_profile(new_subject())
    second = accounts.ensure_profile(new_subject())

    assert first.member_id != second.member_id
    assert re.fullmatch(r"M-[0-9A-HJKMNP-TV-Z]{8}", first.member_id)


def test_ensuring_one_subject_twice_leaves_one_unchanged_profile(
    database: Engine, new_subject: NewSubject
) -> None:
    subject = new_subject()

    first = accounts.ensure_profile(subject)
    before = rows_of(database, subject)
    second = accounts.ensure_profile(subject)

    assert first == second
    assert rows_of(database, subject) == before
    assert len(before) == 1
    assert before[0]["member_id"] == first.member_id
    assert before[0]["version"] == 1
    assert before[0]["created_at"] == before[0]["changed_at"]


def test_reading_a_new_member_answers_an_incomplete_profile(new_subject: NewSubject) -> None:
    subject = new_subject()
    ensured = accounts.ensure_profile(subject)

    member = accounts.read_member(subject)

    assert member.member_id == ensured.member_id
    assert member.display_name is None
    assert member.complete is False


def test_two_first_sign_ins_at_once_create_one_profile(
    database: Engine, new_subject: NewSubject, monkeypatch: pytest.MonkeyPatch
) -> None:
    subject = new_subject()
    # Each call waits inside its open transaction, before its insert, for the other one.
    both_open = threading.Barrier(2, timeout=10)

    def draw() -> str:
        both_open.wait()
        return member_id.new_member_id()

    monkeypatch.setattr(repository, "new_member_id", draw)

    with ThreadPoolExecutor(max_workers=2) as pool:
        calls = [pool.submit(accounts.ensure_profile, subject) for _ in range(2)]
        first, second = (call.result(timeout=20) for call in calls)

    assert first == second
    assert [row["member_id"] for row in rows_of(database, subject)] == [first.member_id]


def test_a_second_sign_in_waits_for_the_first_to_commit_and_reads_its_profile(
    database: Engine, new_subject: NewSubject
) -> None:
    subject = new_subject()

    with ThreadPoolExecutor(max_workers=1) as pool:
        with Session(database) as session, session.begin():
            first = repository.ensure_profile(session, subject)
            waiting = pool.submit(accounts.ensure_profile, subject)
            with pytest.raises(TimeoutError):
                waiting.result(timeout=1)
        second = waiting.result(timeout=10)

    assert second == first
    assert len(rows_of(database, subject)) == 1


def test_a_colliding_member_id_is_drawn_again(
    database: Engine, new_subject: NewSubject, monkeypatch: pytest.MonkeyPatch
) -> None:
    taken = accounts.ensure_profile(new_subject()).member_id
    free = member_id.new_member_id()
    remaining = iter([taken, taken, free])
    monkeypatch.setattr(repository, "new_member_id", lambda: next(remaining))
    subject = new_subject()

    assert accounts.ensure_profile(subject).member_id == free
    assert [row["member_id"] for row in rows_of(database, subject)] == [free]


def test_only_collisions_leave_no_profile(
    database: Engine, new_subject: NewSubject, monkeypatch: pytest.MonkeyPatch
) -> None:
    taken = accounts.ensure_profile(new_subject()).member_id
    monkeypatch.setattr(repository, "new_member_id", lambda: taken)
    subject = new_subject()

    with pytest.raises(accounts.MemberIdExhaustedError):
        accounts.ensure_profile(subject)

    assert rows_of(database, subject) == []


def tables(connection: Connection) -> set[str]:
    return set(inspect(connection).get_table_names(schema="accounts"))


def test_downgrading_the_revision_drops_the_schema_and_its_three_tables(
    database: Engine,
) -> None:
    spec = importlib.util.spec_from_file_location("revision_0003", REVISION)
    assert spec is not None
    assert spec.loader is not None
    revision = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(revision)

    # PostgreSQL's DDL is transactional: the rollback leaves the database as it was.
    with database.connect() as connection:
        transaction = connection.begin()
        try:
            assert tables(connection) == {"profile", "session", "sign_in_attempt"}
            with Operations.context(MigrationContext.configure(connection)):
                revision.downgrade()
            assert "accounts" not in inspect(connection).get_schema_names()
        finally:
            transaction.rollback()
