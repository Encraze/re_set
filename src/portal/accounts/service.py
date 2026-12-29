"""Accounts' use cases, each one transaction."""

from collections.abc import Iterator
from contextlib import contextmanager

from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from portal.accounts import repository
from portal.accounts.models import MemberNotFoundError, Profile, ProfileStoreError
from portal.db import engine


@contextmanager
def _transaction() -> Iterator[Session]:
    try:
        with Session(engine()) as session, session.begin():
            yield session
    except SQLAlchemyError as error:
        # SQLAlchemy's message carries the statement's parameters, the subject among them.
        raise ProfileStoreError(f"the profile store failed: {type(error).__name__}") from None


def ensure_profile(subject: str) -> Profile:
    """Return the profile of a provider subject, creating it the first time.

    Raises:
        MemberIdExhaustedError: no free member id could be drawn for a new profile.
        ProfileStoreError: the database failed.

    """
    with _transaction() as session:
        return repository.ensure_profile(session, subject)


def read_member(subject: str) -> Profile:
    """Return the display name or none, the member id and the completeness of a member.

    Raises:
        MemberNotFoundError: the subject has no profile.
        ProfileStoreError: the database failed.

    """
    with _transaction() as session:
        profile = repository.find_profile(session, subject)
        if profile is None:
            raise MemberNotFoundError("the subject has no profile")
        return profile
