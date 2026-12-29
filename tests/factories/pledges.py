"""Factories of pledges with their journal entries, with random ids and no personal data."""

from dataclasses import dataclass, replace
from datetime import UTC, datetime, timedelta
from uuid import UUID, uuid4

from portal.funding.domain.pledge import (
    Currency,
    JournalEntry,
    Pledge,
    WithdrawalCause,
    make_pledge,
)

MADE_AT = datetime(2027, 3, 1, 12, 0, tzinfo=UTC)
WITHDRAWN_AT = MADE_AT + timedelta(days=1)


@dataclass(frozen=True)
class PledgeFixture:
    """A pledge as it is now and every journal entry that led to it, oldest first."""

    pledge: Pledge
    entries: tuple[JournalEntry, ...]


def new_pledge(
    *,
    pledge_id: UUID | None = None,
    investor_id: UUID | None = None,
    project_id: UUID | None = None,
    amount: int = 5_000,
    currency: Currency = Currency.EUR,
    at: datetime = MADE_AT,
) -> PledgeFixture:
    """Build a standing pledge at version 1, with its `made` entry."""
    written = make_pledge(
        investor_id=investor_id or uuid4(),
        project_id=project_id or uuid4(),
        amount=amount,
        currency=currency,
        accepted_last_minute=0,
        now=at,
    )
    assert written.entry is not None
    saved = replace(written.pledge, id=pledge_id or uuid4())
    return PledgeFixture(saved, (written.entry,))


def new_withdrawn_pledge(
    *,
    cause: WithdrawalCause = WithdrawalCause.TAKEN_BACK,
    pledge_id: UUID | None = None,
    investor_id: UUID | None = None,
    project_id: UUID | None = None,
    amount: int = 5_000,
    currency: Currency = Currency.EUR,
    made_at: datetime = MADE_AT,
    withdrawn_at: datetime = WITHDRAWN_AT,
) -> PledgeFixture:
    """Build the same pledge withdrawn, with its `made` and `withdrawn` entries."""
    standing = new_pledge(
        pledge_id=pledge_id,
        investor_id=investor_id,
        project_id=project_id,
        amount=amount,
        currency=currency,
        at=made_at,
    )
    written = standing.pledge.withdraw(cause=cause, now=withdrawn_at)
    assert written.entry is not None
    return PledgeFixture(written.pledge, (*standing.entries, written.entry))
