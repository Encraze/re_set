"""The conditions a member misses for a new pledge."""

from datetime import UTC, datetime
from uuid import uuid4

import pytest
from tests.factories.readers import FakeAccounts, FakeParticipation, FakeProjects

from portal.funding.domain.conditions import (
    PledgingCondition,
    PledgingConditionsMissingError,
    missing_conditions,
)
from portal.funding.domain.errors import FundingError
from portal.funding.domain.pledge import Currency, make_pledge
from portal.funding.domain.readers import (
    AccountsReader,
    ParticipationReader,
    ProjectFacts,
    ProjectRole,
    ProjectsReader,
    ProjectStage,
    VerificationState,
)

APPROVED = VerificationState.APPROVED
PENDING = VerificationState.PENDING
NONE = VerificationState.NONE
INVESTOR = ProjectRole.INVESTOR
FUNDING = ProjectStage.FUNDING


def test_names_nothing_when_every_condition_is_met() -> None:
    assert missing_conditions(APPROVED, INVESTOR, FUNDING) == ()


@pytest.mark.parametrize(
    ("verification", "role", "stage", "expected"),
    [
        (NONE, INVESTOR, FUNDING, ("verification_missing",)),
        (PENDING, INVESTOR, FUNDING, ("verification_pending",)),
        (APPROVED, None, FUNDING, ("investor_role_missing",)),
        (APPROVED, ProjectRole.FOLLOWER, FUNDING, ("investor_role_missing",)),
        (APPROVED, ProjectRole.CONTRIBUTOR, FUNDING, ("investor_role_missing",)),
        (APPROVED, INVESTOR, ProjectStage.IDEA, ("funding_stage_missing",)),
        (APPROVED, INVESTOR, ProjectStage.PREP, ("funding_stage_missing",)),
        (APPROVED, INVESTOR, ProjectStage.IMPLEMENTATION, ("funding_stage_missing",)),
        (APPROVED, INVESTOR, ProjectStage.LIVE, ("funding_stage_missing",)),
    ],
)
def test_names_the_one_missing_condition(
    verification: VerificationState,
    role: ProjectRole | None,
    stage: ProjectStage,
    expected: tuple[str, ...],
) -> None:
    assert missing_conditions(verification, role, stage) == expected


@pytest.mark.parametrize(
    ("verification", "role", "stage", "expected"),
    [
        (NONE, None, FUNDING, ("verification_missing", "investor_role_missing")),
        (PENDING, INVESTOR, ProjectStage.IDEA, ("verification_pending", "funding_stage_missing")),
        (APPROVED, None, ProjectStage.LIVE, ("investor_role_missing", "funding_stage_missing")),
    ],
)
def test_names_both_missing_conditions(
    verification: VerificationState,
    role: ProjectRole | None,
    stage: ProjectStage,
    expected: tuple[str, ...],
) -> None:
    assert missing_conditions(verification, role, stage) == expected


@pytest.mark.parametrize(
    ("verification", "first"),
    [(NONE, "verification_missing"), (PENDING, "verification_pending")],
)
def test_names_all_three_missing_conditions(verification: VerificationState, first: str) -> None:
    assert missing_conditions(verification, None, ProjectStage.IDEA) == (
        first,
        "investor_role_missing",
        "funding_stage_missing",
    )


def test_condition_names_are_those_of_the_contract() -> None:
    assert [condition.value for condition in PledgingCondition] == [
        "verification_missing",
        "verification_pending",
        "investor_role_missing",
        "funding_stage_missing",
    ]


def test_error_carries_the_missing_conditions() -> None:
    missing = missing_conditions(NONE, None, FUNDING)

    error = PledgingConditionsMissingError(missing)

    assert error.missing_conditions == missing


def test_error_refuses_an_empty_list() -> None:
    with pytest.raises(ValueError, match="at least one"):
        PledgingConditionsMissingError(())


def test_fakes_answer_the_three_readers_inside_the_given_transaction() -> None:
    member, owner, project = uuid4(), uuid4(), uuid4()
    facts = ProjectFacts(owner, ProjectStage.FUNDING, 50_000, Currency.EUR)
    fake_accounts = FakeAccounts(
        administrators={owner}, verifications={member: PENDING}, names={member: "Ada"}
    )
    fake_projects = FakeProjects({project: facts})
    fake_participation = FakeParticipation({(member, project): INVESTOR})
    accounts: AccountsReader[object] = fake_accounts
    projects: ProjectsReader[object] = fake_projects
    participation: ParticipationReader[object] = fake_participation
    transaction = object()

    assert accounts.is_administrator(owner, transaction)
    assert not accounts.is_administrator(member, transaction)
    assert accounts.verification_state(member, transaction) is PENDING
    assert accounts.verification_state(owner, transaction) is NONE
    assert accounts.display_names([member, owner], transaction) == {member: "Ada"}
    assert projects.project_facts(project, transaction) == facts
    assert projects.project_facts(uuid4(), transaction) is None
    assert participation.role(member, project, transaction) is INVESTOR
    assert participation.role(owner, project, transaction) is None
    seen = fake_accounts.transactions + fake_projects.transactions
    seen += fake_participation.transactions
    assert seen == [transaction] * 9


def test_error_is_a_funding_error() -> None:
    error = PledgingConditionsMissingError(missing_conditions(NONE, None, FUNDING))

    assert isinstance(error, FundingError)
    assert str(error) == "verification_missing, investor_role_missing"
    assert error.message == "You cannot pledge on this project yet"


def test_a_pledge_takes_the_currency_of_the_projects_facts() -> None:
    project = uuid4()
    facts = ProjectFacts(uuid4(), FUNDING, 50_000, Currency.EUR)
    read = FakeProjects({project: facts}).project_facts(project, object())
    assert read is not None

    write = make_pledge(
        investor_id=uuid4(),
        project_id=project,
        amount=5_000,
        currency=read.currency,
        accepted_last_minute=0,
        now=datetime(2027, 3, 1, tzinfo=UTC),
    )

    assert type(read.currency) is Currency
    assert write.pledge.currency is Currency.EUR
