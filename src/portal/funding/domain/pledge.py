"""The pledge: its amount, its journal entries and the rules of making, changing and withdrawing."""

import re
from dataclasses import dataclass, field, replace
from datetime import datetime
from enum import StrEnum
from uuid import UUID

from portal.funding.domain.errors import (
    InvalidAmountError,
    NotAllowedError,
    PledgeChangedError,
    TooManyPledgeChangesError,
)

MAX_AMOUNT = 999_999_999_999_999
CHANGES_PER_MINUTE = 10
_AMOUNT_DIGITS = re.compile(r"[1-9][0-9]{0,14}")


class Currency(StrEnum):
    """The currency of a pledge, copied from its project."""

    USD = "USD"
    EUR = "EUR"


class ChangeKind(StrEnum):
    """What a journal entry records."""

    MADE = "made"
    CHANGED = "changed"
    WITHDRAWN = "withdrawn"


class WithdrawalCause(StrEnum):
    """Why a pledge was withdrawn."""

    TAKEN_BACK = "taken_back"
    LEFT_PROJECT = "left_project"
    ROLE_CHANGED = "role_changed"
    VERIFICATION_REMOVED = "verification_removed"


COUNTED_KINDS = frozenset({ChangeKind.MADE, ChangeKind.CHANGED})
"""The journal kinds that count toward the limit per minute. A withdrawal never does."""


def parse_amount(raw: object) -> int:
    """Read an amount given as a whole number or as a string of digits.

    Raises:
        InvalidAmountError: The value is anything else, or lies outside 1 to `MAX_AMOUNT`.

    """
    if isinstance(raw, str) and _AMOUNT_DIGITS.fullmatch(raw):
        return int(raw)
    if isinstance(raw, int) and not isinstance(raw, bool) and 1 <= raw <= MAX_AMOUNT:
        return raw
    raise InvalidAmountError


def ensure_change_allowed(accepted_last_minute: int) -> None:
    """Check the limit before one more making or change.

    Args:
        accepted_last_minute: The investor's accepted makings and changes within the last minute,
            across all projects.

    Raises:
        TooManyPledgeChangesError: The limit is already reached.

    """
    if accepted_last_minute >= CHANGES_PER_MINUTE:
        raise TooManyPledgeChangesError


@dataclass(frozen=True, kw_only=True)
class JournalEntry:
    """One making, change or withdrawal. It is stored under the id of the pledge it came with."""

    pledge_version: int
    kind: ChangeKind
    amount: int = field(repr=False)
    created_at: datetime
    withdrawal_cause: WithdrawalCause | None = None


@dataclass(frozen=True, kw_only=True)
class Pledge:
    """An investor's pledge on a project. `id` is None until PostgreSQL has generated it."""

    id: UUID | None
    investor_id: UUID
    project_id: UUID
    amount: int = field(repr=False)
    currency: Currency
    version: int
    created_at: datetime
    last_changed_at: datetime
    withdrawn_at: datetime | None = None
    withdrawal_cause: WithdrawalCause | None = None

    def __post_init__(self) -> None:
        """Refuse a state that the database would accept and the rules do not."""
        if parse_amount(self.amount) != self.amount:
            raise InvalidAmountError
        if (self.withdrawn_at is None) != (self.withdrawal_cause is None):
            raise ValueError("A withdrawal date and cause are set together")

    @property
    def is_standing(self) -> bool:
        """Say whether the pledge has not been withdrawn."""
        return self.withdrawn_at is None

    def change(
        self,
        *,
        investor_id: UUID,
        amount: object,
        version: int,
        accepted_last_minute: int,
        now: datetime,
    ) -> "PledgeWrite":
        """Change the amount. The same amount changes nothing and gives no entry.

        Args:
            investor_id: The member who asks.
            amount: The new amount, as `parse_amount` reads it.
            version: The version the investor saw.
            accepted_last_minute: As `ensure_change_allowed` takes it.
            now: The time of the change.

        Raises:
            InvalidAmountError: The amount is not allowed.
            NotAllowedError: The pledge belongs to another investor.
            PledgeChangedError: The pledge was changed or withdrawn since the investor saw it.
            TooManyPledgeChangesError: The limit is already reached.

        """
        new_amount = parse_amount(amount)
        self._ensure_seen_by_its_investor(investor_id, version)
        if new_amount == self.amount:
            return PledgeWrite(self, None)
        ensure_change_allowed(accepted_last_minute)
        changed = replace(self, amount=new_amount, version=self.version + 1, last_changed_at=now)
        return PledgeWrite(changed, changed._entry(ChangeKind.CHANGED))

    def take_back(self, *, investor_id: UUID, version: int, now: datetime) -> "PledgeWrite":
        """Withdraw the pledge at its investor's request. No limit applies.

        Raises:
            NotAllowedError: The pledge belongs to another investor.
            PledgeChangedError: The pledge was changed or withdrawn since the investor saw it.

        """
        self._ensure_seen_by_its_investor(investor_id, version)
        return self.withdraw(cause=WithdrawalCause.TAKEN_BACK, now=now)

    def withdraw(self, *, cause: WithdrawalCause, now: datetime) -> "PledgeWrite":
        """Withdraw a standing pledge for good. The caller has checked who may ask for it.

        Raises:
            PledgeChangedError: The pledge is already withdrawn.

        """
        if not self.is_standing:
            raise PledgeChangedError(self)
        withdrawn = replace(
            self,
            version=self.version + 1,
            last_changed_at=now,
            withdrawn_at=now,
            withdrawal_cause=cause,
        )
        return PledgeWrite(withdrawn, withdrawn._entry(ChangeKind.WITHDRAWN))

    def _ensure_seen_by_its_investor(self, investor_id: UUID, version: int) -> None:
        if investor_id != self.investor_id:
            raise NotAllowedError
        if not self.is_standing or version != self.version:
            raise PledgeChangedError(self)

    def _entry(self, kind: ChangeKind) -> JournalEntry:
        return JournalEntry(
            pledge_version=self.version,
            kind=kind,
            amount=self.amount,
            created_at=self.last_changed_at,
            withdrawal_cause=self.withdrawal_cause,
        )


@dataclass(frozen=True)
class PledgeWrite:
    """A pledge after an action, with the entry to save beside it, or None if nothing changed."""

    pledge: Pledge
    entry: JournalEntry | None


def make_pledge(
    *,
    investor_id: UUID,
    project_id: UUID,
    amount: object,
    currency: Currency,
    accepted_last_minute: int,
    now: datetime,
) -> PledgeWrite:
    """Make a pledge at version 1. The caller has checked the conditions and any existing pledge.

    Raises:
        InvalidAmountError: The amount is not allowed.
        TooManyPledgeChangesError: The limit is already reached.

    """
    pledged = parse_amount(amount)
    ensure_change_allowed(accepted_last_minute)
    pledge = Pledge(
        id=None,
        investor_id=investor_id,
        project_id=project_id,
        amount=pledged,
        currency=currency,
        version=1,
        created_at=now,
        last_changed_at=now,
    )
    return PledgeWrite(pledge, pledge._entry(ChangeKind.MADE))
