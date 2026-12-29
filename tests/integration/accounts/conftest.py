"""The compose stack's PostgreSQL after `alembic upgrade head`, for Accounts' tests.

Run with the database service up: `sh scripts/migrate.sh upgrade head`, then
`uv run pytest tests/integration/accounts`.
"""

from collections.abc import Callable, Iterator
from uuid import uuid4

import pytest
from sqlalchemy import Engine, text

from portal.db import engine


@pytest.fixture
def database() -> Engine:
    return engine()


@pytest.fixture
def new_subject(database: Engine) -> Iterator[Callable[[], str]]:
    """Hand out subjects no other test uses, and remove their profiles afterwards."""
    subjects: list[str] = []

    def make() -> str:
        subjects.append(f"test-{uuid4()}")
        return subjects[-1]

    yield make

    with database.begin() as connection:
        connection.execute(
            text("DELETE FROM accounts.profile WHERE subject = ANY(:subjects)"),
            {"subjects": subjects},
        )
