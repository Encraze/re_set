"""The pledge's rules: amount, making, changing, withdrawing, the limit and the errors."""

from datetime import timedelta
from decimal import Decimal
from uuid import uuid4

import pytest
from tests.factories.pledges import MADE_AT, new_pledge, new_withdrawn_pledge

from portal.funding.domain.errors import (
    FundingError,
    InvalidAmountError,
    NotAllowedError,
    PledgeChangedError,
    PledgeExistsError,
    PledgeNotFoundError,
    ProjectNotFoundError,
    TooManyPledgeChangesError,
)
from portal.funding.domain.pledge import (
    COUNTED_KINDS,
    MAX_AMOUNT,
    ChangeKind,
    Currency,
    JournalEntry,
    Pledge,
    WithdrawalCause,
    ensure_change_allowed,
    make_pledge,
    parse_amount,
)

LATER = MADE_AT + timedelta(hours=1)
SIXTEEN_DIGITS = 1_000_000_000_000_000
INVALID_AMOUNTS: list[object] = [
    None,
    "",
    " ",
    0,
    "0",
    -1,
    "-1",
    1.5,
    5000.0,
    "1.5",
    Decimal("1.5"),
    "abc",
    "1e3",
    " 5000",
    "5,000",
    "\u0665",
    True,
    SIXTEEN_DIGITS,
    str(SIXTEEN_DIGITS),
]


def test_the_largest_amount_has_fifteen_digits() -> None:
    assert MAX_AMOUNT == 999_999_999_999_999


@pytest.mark.parametrize("raw", [1, "1", 999_999_999_999_999, "999999999999999"])
def test_amount_at_either_bound_passes(raw: object) -> None:
    assert parse_amount(raw) == int(str(raw))


@pytest.mark.parametrize("raw", INVALID_AMOUNTS)
def test_amount_outside_the_rule_is_refused(raw: object) -> None:
    with pytest.raises(InvalidAmountError):
        parse_amount(raw)


@pytest.mark.parametrize("raw", INVALID_AMOUNTS)
def test_making_and_changing_refuse_an_invalid_amount(raw: object) -> None:
    pledge = new_pledge().pledge

    with pytest.raises(InvalidAmountError):
        make_pledge(
            investor_id=uuid4(),
            project_id=uuid4(),
            amount=raw,
            currency=Currency.EUR,
            accepted_last_minute=0,
            now=LATER,
        )
    with pytest.raises(InvalidAmountError):
        pledge.change(
            investor_id=pledge.investor_id,
            amount=raw,
            version=pledge.version,
            accepted_last_minute=0,
            now=LATER,
        )


@pytest.mark.parametrize("amount", [0, "5000", SIXTEEN_DIGITS])
def test_a_pledge_cannot_hold_an_invalid_amount(amount: int) -> None:
    with pytest.raises(InvalidAmountError):
        Pledge(
            id=uuid4(),
            investor_id=uuid4(),
            project_id=uuid4(),
            amount=amount,
            currency=Currency.EUR,
            version=1,
            created_at=MADE_AT,
            last_changed_at=MADE_AT,
        )


@pytest.mark.parametrize(
    ("withdrawn_at", "cause"), [(LATER, None), (None, WithdrawalCause.TAKEN_BACK)]
)
def test_withdrawal_date_and_cause_are_both_set_or_both_empty(
    withdrawn_at: object, cause: object
) -> None:
    with pytest.raises(ValueError, match="together"):
        Pledge(
            id=uuid4(),
            investor_id=uuid4(),
            project_id=uuid4(),
            amount=5_000,
            currency=Currency.EUR,
            version=1,
            created_at=MADE_AT,
            last_changed_at=MADE_AT,
            withdrawn_at=withdrawn_at,  # type: ignore[arg-type]
            withdrawal_cause=cause,  # type: ignore[arg-type]
        )


def test_the_values_are_those_of_the_data_model() -> None:
    assert {c.value for c in Currency} == {"USD", "EUR"}
    assert {k.value for k in ChangeKind} == {"made", "changed", "withdrawn"}
    assert {c.value for c in WithdrawalCause} == {
        "taken_back",
        "left_project",
        "role_changed",
        "verification_removed",
    }


def test_making_gives_a_standing_pledge_at_version_one_and_its_entry() -> None:
    investor_id, project_id = uuid4(), uuid4()

    written = make_pledge(
        investor_id=investor_id,
        project_id=project_id,
        amount="5000",
        currency=Currency.USD,
        accepted_last_minute=0,
        now=MADE_AT,
    )

    assert written.pledge == Pledge(
        id=None,
        investor_id=investor_id,
        project_id=project_id,
        amount=5_000,
        currency=Currency.USD,
        version=1,
        created_at=MADE_AT,
        last_changed_at=MADE_AT,
    )
    assert written.pledge.is_standing
    assert written.entry == JournalEntry(
        pledge_version=1, kind=ChangeKind.MADE, amount=5_000, created_at=MADE_AT
    )


def test_changing_gives_the_new_amount_version_date_and_entry() -> None:
    pledge = new_pledge().pledge

    written = pledge.change(
        investor_id=pledge.investor_id,
        amount=8_000,
        version=1,
        accepted_last_minute=0,
        now=LATER,
    )

    assert (written.pledge.amount, written.pledge.version) == (8_000, 2)
    assert (written.pledge.created_at, written.pledge.last_changed_at) == (MADE_AT, LATER)
    assert written.pledge.id == pledge.id
    assert written.entry == JournalEntry(
        pledge_version=2, kind=ChangeKind.CHANGED, amount=8_000, created_at=LATER
    )


def test_taking_back_withdraws_and_keeps_the_amount() -> None:
    pledge = new_pledge().pledge

    written = pledge.take_back(investor_id=pledge.investor_id, version=1, now=LATER)

    assert not written.pledge.is_standing
    assert (written.pledge.amount, written.pledge.version) == (5_000, 2)
    assert written.pledge.withdrawn_at == written.pledge.last_changed_at == LATER
    assert written.pledge.withdrawal_cause is WithdrawalCause.TAKEN_BACK
    assert written.entry == JournalEntry(
        pledge_version=2,
        kind=ChangeKind.WITHDRAWN,
        amount=5_000,
        created_at=LATER,
        withdrawal_cause=WithdrawalCause.TAKEN_BACK,
    )


@pytest.mark.parametrize("cause", list(WithdrawalCause))
def test_withdrawing_records_the_cause(cause: WithdrawalCause) -> None:
    written = new_pledge().pledge.withdraw(cause=cause, now=LATER)

    assert written.pledge.withdrawal_cause is cause
    assert written.entry is not None
    assert written.entry.withdrawal_cause is cause


def test_an_outdated_change_is_refused_with_the_pledge_as_it_is() -> None:
    pledge = new_pledge().pledge
    current = pledge.change(
        investor_id=pledge.investor_id,
        amount=8_000,
        version=1,
        accepted_last_minute=0,
        now=LATER,
    ).pledge

    with pytest.raises(PledgeChangedError) as refused:
        current.change(
            investor_id=current.investor_id,
            amount=9_000,
            version=1,
            accepted_last_minute=0,
            now=LATER,
        )

    assert refused.value.pledge == current


def test_an_outdated_withdrawal_is_refused() -> None:
    pledge = new_pledge().pledge

    with pytest.raises(PledgeChangedError):
        pledge.take_back(investor_id=pledge.investor_id, version=2, now=LATER)


@pytest.mark.parametrize("version", [1, 2])
@pytest.mark.parametrize("amount", [5_000, 9_000])
def test_a_withdrawn_pledge_is_never_changed(version: int, amount: int) -> None:
    pledge = new_withdrawn_pledge().pledge

    with pytest.raises(PledgeChangedError) as refused:
        pledge.change(
            investor_id=pledge.investor_id,
            amount=amount,
            version=version,
            accepted_last_minute=0,
            now=LATER,
        )

    assert refused.value.pledge == pledge


def test_a_withdrawn_pledge_is_not_withdrawn_again() -> None:
    pledge = new_withdrawn_pledge().pledge

    with pytest.raises(PledgeChangedError):
        pledge.take_back(investor_id=pledge.investor_id, version=2, now=LATER)
    with pytest.raises(PledgeChangedError):
        pledge.withdraw(cause=WithdrawalCause.LEFT_PROJECT, now=LATER)


def test_only_its_investor_changes_or_takes_back_a_pledge() -> None:
    pledge = new_pledge().pledge

    with pytest.raises(NotAllowedError):
        pledge.change(
            investor_id=uuid4(),
            amount=8_000,
            version=9,
            accepted_last_minute=10,
            now=LATER,
        )
    with pytest.raises(NotAllowedError):
        pledge.take_back(investor_id=uuid4(), version=9, now=LATER)


@pytest.mark.parametrize("accepted", [0, 10])
def test_the_same_amount_records_nothing_even_at_the_limit(accepted: int) -> None:
    pledge = new_pledge().pledge

    written = pledge.change(
        investor_id=pledge.investor_id,
        amount="5000",
        version=1,
        accepted_last_minute=accepted,
        now=LATER,
    )

    assert written.entry is None
    assert written.pledge == pledge
    assert (written.pledge.version, written.pledge.last_changed_at) == (1, MADE_AT)


def test_the_tenth_passes_and_the_eleventh_is_refused() -> None:
    ensure_change_allowed(accepted_last_minute=9)
    with pytest.raises(TooManyPledgeChangesError):
        ensure_change_allowed(accepted_last_minute=10)


def test_making_and_changing_keep_the_limit() -> None:
    pledge = new_pledge().pledge

    def make(accepted: int) -> None:
        make_pledge(
            investor_id=uuid4(),
            project_id=uuid4(),
            amount=1,
            currency=Currency.EUR,
            accepted_last_minute=accepted,
            now=LATER,
        )

    def change(accepted: int) -> None:
        pledge.change(
            investor_id=pledge.investor_id,
            amount=8_000,
            version=1,
            accepted_last_minute=accepted,
            now=LATER,
        )

    for act in (make, change):
        act(9)
        with pytest.raises(TooManyPledgeChangesError):
            act(10)


def test_a_withdrawal_never_counts_toward_the_limit() -> None:
    assert {ChangeKind.MADE, ChangeKind.CHANGED} == COUNTED_KINDS


@pytest.mark.parametrize(
    "error",
    [
        InvalidAmountError(),
        PledgeExistsError(new_pledge(amount=987_654).pledge),
        PledgeChangedError(new_pledge(amount=987_654).pledge),
        TooManyPledgeChangesError(),
        NotAllowedError(),
        PledgeNotFoundError(),
        ProjectNotFoundError(),
    ],
    ids=lambda error: type(error).__name__,
)
def test_no_error_message_holds_an_amount(error: FundingError) -> None:
    assert isinstance(error, FundingError)
    assert str(error)
    assert not any(character.isdigit() for character in f"{error} {error!r} {error.args}")


def test_an_amount_never_shows_in_the_printed_form() -> None:
    fixture = new_pledge(amount=987_654)

    assert "987654" not in f"{fixture.pledge!r} {fixture.entries[0]!r}"


def test_pledge_exists_carries_the_existing_pledge() -> None:
    pledge = new_pledge().pledge

    assert PledgeExistsError(pledge).pledge is pledge


def test_factories_build_the_pledges_the_data_model_asks_for() -> None:
    standing = new_pledge()
    withdrawn = new_withdrawn_pledge(cause=WithdrawalCause.VERIFICATION_REMOVED)

    assert (standing.pledge.amount, standing.pledge.currency) == (5_000, Currency.EUR)
    assert standing.pledge.version == 1
    assert standing.pledge.id is not None
    assert [e.kind for e in standing.entries] == [ChangeKind.MADE]
    assert withdrawn.pledge.withdrawal_cause is WithdrawalCause.VERIFICATION_REMOVED
    assert [e.pledge_version for e in withdrawn.entries] == [1, 2]
    assert [e.kind for e in withdrawn.entries] == [ChangeKind.MADE, ChangeKind.WITHDRAWN]
