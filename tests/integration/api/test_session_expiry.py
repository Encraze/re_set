"""Sessions against PostgreSQL: how they end, and that an ended one leaves no row.

Run with the database service up: `sh scripts/migrate.sh upgrade head`, then
`uv run pytest tests/integration/api`. Time passes by moving a row's times back.
"""

import hashlib
from collections.abc import Iterator
from typing import Any
from uuid import uuid4

import pytest
from sqlalchemy import Engine, text

from portal.api.sessions import OpenedSession, SessionStore
from portal.db import engine


@pytest.fixture
def database() -> Engine:
    return engine()


@pytest.fixture
def subject(database: Engine) -> Iterator[str]:
    """A subject no other test uses, whose sessions are removed afterwards."""
    name = f"test-{uuid4()}"
    yield name
    with database.begin() as connection:
        connection.execute(
            text("DELETE FROM accounts.session WHERE subject = :subject"), {"subject": name}
        )


@pytest.fixture
def store() -> SessionStore:
    return SessionStore()


@pytest.fixture
def opened(store: SessionStore, subject: str) -> OpenedSession:
    return store.open(subject)


def rows_of(database: Engine, subject: str) -> list[Any]:
    query = text("SELECT * FROM accounts.session WHERE subject = :subject")
    with database.connect() as connection:
        return list(connection.execute(query, {"subject": subject}).mappings())


def age(database: Engine, subject: str, *, idle: str, opened: str) -> None:
    """Move the subject's sessions back: last seen `idle` ago, opened `opened` ago."""
    statement = text(
        "UPDATE accounts.session SET last_seen_at = now() - CAST(:idle AS interval), "
        "created_at = now() - CAST(:opened AS interval) WHERE subject = :subject"
    )
    with database.begin() as connection:
        connection.execute(statement, {"idle": idle, "opened": opened, "subject": subject})


def test_an_opened_session_resolves_and_is_stored_only_as_a_hash(
    database: Engine, store: SessionStore, subject: str, opened: OpenedSession
) -> None:
    live = store.resolve(opened.session_id)

    assert live is not None
    assert live.subject == subject
    [row] = rows_of(database, subject)
    assert row["state_token"] == live.state_token
    assert row["session_hash"] == hashlib.sha256(opened.session_id.encode()).hexdigest()
    assert opened.session_id not in map(str, row.values())


def test_every_session_gets_its_own_id_and_token(store: SessionStore, subject: str) -> None:
    first, second = store.open(subject), store.open(subject)

    tokens = [store.resolve(one.session_id) for one in (first, second)]

    assert first.session_id != second.session_id
    assert tokens[0] != tokens[1]


def test_an_unknown_session_id_resolves_to_none(store: SessionStore) -> None:
    assert store.resolve("no-such-session") is None


@pytest.mark.parametrize(
    ("idle", "opened_ago"),
    [("30 minutes", "31 minutes"), ("0 minutes", "10 hours")],
    ids=["idle for 30 minutes", "open for 10 hours"],
)
def test_an_ended_session_counts_as_none_and_its_row_is_deleted(
    database: Engine,
    store: SessionStore,
    subject: str,
    opened: OpenedSession,
    idle: str,
    opened_ago: str,
) -> None:
    age(database, subject, idle=idle, opened=opened_ago)

    assert store.resolve(opened.session_id) is None
    assert rows_of(database, subject) == []


def test_a_session_just_inside_both_limits_is_live(
    database: Engine, store: SessionStore, subject: str, opened: OpenedSession
) -> None:
    age(database, subject, idle="29 minutes", opened="9 hours 59 minutes")

    assert store.resolve(opened.session_id) is not None


def test_the_last_seen_time_is_written_at_most_once_a_minute(
    database: Engine, store: SessionStore, subject: str, opened: OpenedSession
) -> None:
    age(database, subject, idle="2 minutes", opened="5 minutes")
    [aged] = rows_of(database, subject)

    store.resolve(opened.session_id)
    [first] = rows_of(database, subject)
    store.resolve(opened.session_id)
    [second] = rows_of(database, subject)

    assert first["last_seen_at"] > aged["last_seen_at"]
    assert second["last_seen_at"] == first["last_seen_at"]
    assert second["created_at"] == aged["created_at"]


def test_opening_a_session_deletes_the_ended_ones(
    database: Engine, store: SessionStore, subject: str, opened: OpenedSession
) -> None:
    age(database, subject, idle="31 minutes", opened="1 hour")

    store.open(subject)

    [row] = rows_of(database, subject)
    assert row["session_hash"] != hashlib.sha256(opened.session_id.encode()).hexdigest()


def test_ending_a_session_deletes_it(
    database: Engine, store: SessionStore, subject: str, opened: OpenedSession
) -> None:
    store.end(opened.session_id)

    assert store.resolve(opened.session_id) is None
    assert rows_of(database, subject) == []
