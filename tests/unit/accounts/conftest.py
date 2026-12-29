"""A stand-in for the SQLAlchemy session, so Accounts' rules run without a database."""

from collections.abc import Iterator
from contextlib import contextmanager
from typing import Any

import pytest
from sqlalchemy.dialects import postgresql

from portal.accounts.models import ProfileRow


class FakeSession:
    """Keeps profiles in a dict and refuses, as the table does, a taken subject or member id."""

    def __init__(self) -> None:
        self.rows: dict[str, ProfileRow] = {}
        self.drawn: list[str] = []
        self.statements: list[str] = []
        self.transactions: list[str] = []
        self.failure: Exception | None = None

    def add_profile(self, subject: str, member_id: str, display_name: str = "") -> None:
        self.rows[subject] = ProfileRow(
            subject=subject, member_id=member_id, display_name=display_name
        )

    def execute(self, statement: Any) -> None:
        if self.failure:
            raise self.failure
        compiled = statement.compile(dialect=postgresql.dialect())
        self.statements.append(str(compiled))
        subject, member_id = compiled.params["subject"], compiled.params["member_id"]
        self.drawn.append(member_id)
        taken = {row.member_id for row in self.rows.values()}
        if subject not in self.rows and member_id not in taken:
            self.add_profile(subject, member_id)

    def scalar(self, statement: Any) -> ProfileRow | None:
        if self.failure:
            raise self.failure
        params = statement.compile(dialect=postgresql.dialect()).params
        return self.rows.get(params["subject_1"])

    def __enter__(self) -> "FakeSession":
        return self

    def __exit__(self, *exc: object) -> None:
        return None

    @contextmanager
    def begin(self) -> Iterator[None]:
        try:
            yield
        except BaseException:
            self.transactions.append("rolled back")
            raise
        self.transactions.append("committed")


@pytest.fixture
def session() -> FakeSession:
    return FakeSession()
