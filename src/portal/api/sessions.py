"""The members' sessions in `accounts.session`, each known to the browser by a random id."""

import hashlib
import secrets
from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import dataclass, field
from datetime import timedelta

from sqlalchemy import (
    Column,
    ColumnElement,
    Connection,
    DateTime,
    MetaData,
    String,
    Table,
    Text,
    delete,
    func,
    insert,
    or_,
    select,
    update,
)
from sqlalchemy.exc import SQLAlchemyError

from portal.db import engine

SESSION_COOKIE = "__Host-portal-session"
IDLE_LIMIT = timedelta(minutes=30)
ABSOLUTE_LIMIT = timedelta(hours=10)
LAST_SEEN_STEP = timedelta(minutes=1)
RANDOM_BYTES = 32

_sessions = Table(
    "session",
    MetaData(schema="accounts"),
    Column("session_hash", String(64), primary_key=True),
    Column("subject", Text, nullable=False),
    Column("state_token", Text, nullable=False),
    Column("created_at", DateTime(timezone=True), nullable=False),
    Column("last_seen_at", DateTime(timezone=True), nullable=False),
)


@dataclass(frozen=True)
class LiveSession:
    """The session a request came with. Its values stay out of its printed form, and so of logs."""

    subject: str = field(repr=False)
    state_token: str = field(repr=False)


@dataclass(frozen=True)
class OpenedSession:
    """A new session's id, which only the browser's cookie keeps."""

    session_id: str = field(repr=False)


class SessionStoreError(Exception):
    """The database failed while a session was read or written."""


@contextmanager
def _transaction() -> Iterator[Connection]:
    try:
        with engine().begin() as connection:
            yield connection
    except SQLAlchemyError as error:
        # SQLAlchemy's message carries the statement's parameters, the state token among them.
        raise SessionStoreError(f"the session store failed: {type(error).__name__}") from None


def _hash(session_id: str) -> str:
    return hashlib.sha256(session_id.encode()).hexdigest()


def _ended() -> ColumnElement[bool]:
    return or_(
        _sessions.c.last_seen_at <= func.now() - IDLE_LIMIT,
        _sessions.c.created_at <= func.now() - ABSOLUTE_LIMIT,
    )


class SessionStore:
    """Opens, resolves and ends sessions, each in one transaction on the database's clock."""

    def open(self, subject: str) -> OpenedSession:
        """Open a session for a provider subject, and delete every session that has ended.

        Raises:
            SessionStoreError: the database failed.

        """
        session_id = secrets.token_urlsafe(RANDOM_BYTES)
        with _transaction() as connection:
            connection.execute(delete(_sessions).where(_ended()))
            connection.execute(
                insert(_sessions).values(
                    session_hash=_hash(session_id),
                    subject=subject,
                    state_token=secrets.token_urlsafe(RANDOM_BYTES),
                    created_at=func.now(),
                    last_seen_at=func.now(),
                )
            )
        return OpenedSession(session_id)

    def resolve(self, session_id: str) -> LiveSession | None:
        """Return the live session an id names and note that it was seen, or None.

        The row of a session that has ended is deleted.

        Raises:
            SessionStoreError: the database failed.

        """
        named = _sessions.c.session_hash == _hash(session_id)
        unnoted = _sessions.c.last_seen_at <= func.now() - LAST_SEEN_STEP
        with _transaction() as connection:
            row = connection.execute(
                select(
                    _sessions.c.subject,
                    _sessions.c.state_token,
                    _ended().label("ended"),
                    unnoted.label("unnoted"),
                ).where(named)
            ).one_or_none()
            if row is None:
                return None
            # Both writes repeat their condition: another request may have noted the session since.
            if row.ended:
                connection.execute(delete(_sessions).where(named, _ended()))
                return None
            if row.unnoted:
                connection.execute(
                    update(_sessions).where(named, unnoted).values(last_seen_at=func.now())
                )
            return LiveSession(subject=row.subject, state_token=row.state_token)

    def end(self, session_id: str) -> None:
        """End the session an id names, if there is one.

        Raises:
            SessionStoreError: the database failed.

        """
        with _transaction() as connection:
            connection.execute(
                delete(_sessions).where(_sessions.c.session_hash == _hash(session_id))
            )
