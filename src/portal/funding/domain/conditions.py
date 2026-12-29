"""The conditions for making a new pledge, and the error that names the missing ones."""

from collections.abc import Sequence
from enum import StrEnum

from portal.funding.domain.errors import FundingError
from portal.funding.domain.readers import ProjectRole, ProjectStage, VerificationState


class PledgingCondition(StrEnum):
    """A condition a member misses, under its name in the API contract."""

    VERIFICATION_MISSING = "verification_missing"
    VERIFICATION_PENDING = "verification_pending"
    INVESTOR_ROLE_MISSING = "investor_role_missing"
    FUNDING_STAGE_MISSING = "funding_stage_missing"


class PledgingConditionsMissingError(FundingError):
    """A new pledge is refused because the member misses pledging conditions."""

    message = "You cannot pledge on this project yet"

    def __init__(self, missing_conditions: Sequence[PledgingCondition]) -> None:
        """Carry every missing condition.

        Args:
            missing_conditions: All the conditions the member misses.

        Raises:
            ValueError: No condition is given.

        """
        if not missing_conditions:
            raise ValueError("the error needs at least one missing condition")
        super().__init__()
        self.args = (", ".join(missing_conditions),)
        self.missing_conditions = tuple(missing_conditions)


def missing_conditions(
    verification: VerificationState, role: ProjectRole | None, stage: ProjectStage
) -> tuple[PledgingCondition, ...]:
    """Name every condition the member misses for a new pledge.

    Args:
        verification: The state of the member's investor verification.
        role: The member's role on the project, or None when they have not joined it.
        stage: The stage the project is in.

    Returns:
        The missing conditions in the order of the contract, empty when all are met.

    """
    missing: list[PledgingCondition] = []
    if verification is VerificationState.NONE:
        missing.append(PledgingCondition.VERIFICATION_MISSING)
    elif verification is VerificationState.PENDING:
        missing.append(PledgingCondition.VERIFICATION_PENDING)
    if role is not ProjectRole.INVESTOR:
        missing.append(PledgingCondition.INVESTOR_ROLE_MISSING)
    if stage is not ProjectStage.FUNDING:
        missing.append(PledgingCondition.FUNDING_STAGE_MISSING)
    return tuple(missing)
