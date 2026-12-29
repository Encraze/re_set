"""What Funding asks Accounts, Projects and Participation.

Funding states its needs here until those modules offer public interfaces. Every read takes the
caller's open transaction, so that the check of the pledging conditions covers what it read. The
type of the transaction is a parameter, which keeps database code out of the domain.
"""

from collections.abc import Collection, Mapping
from dataclasses import dataclass
from enum import StrEnum
from typing import Protocol
from uuid import UUID

from portal.funding.domain.pledge import Currency


class VerificationState(StrEnum):
    """How far a member's investor verification has come."""

    NONE = "none"
    PENDING = "pending"
    APPROVED = "approved"


class ProjectStage(StrEnum):
    """The stage a project is in."""

    IDEA = "idea"
    FUNDING = "funding"
    PREP = "prep"
    IMPLEMENTATION = "implementation"
    LIVE = "live"


class ProjectRole(StrEnum):
    """The role in which a member joined a project."""

    FOLLOWER = "follower"
    CONTRIBUTOR = "contributor"
    INVESTOR = "investor"


@dataclass(frozen=True)
class ProjectFacts:
    """What Funding needs to know about a project.

    Attributes:
        owner_id: The member who is the idea owner.
        stage: The stage the project is in.
        funding_ask: The funding ask as it is now, in the currency's units; above zero.
        currency: The currency of the funding ask.

    """

    owner_id: UUID
    stage: ProjectStage
    funding_ask: int
    currency: Currency


class AccountsReader[Transaction](Protocol):
    """What Funding reads from Accounts."""

    def is_administrator(self, member_id: UUID, transaction: Transaction) -> bool:
        """Tell whether the member is an administrator."""
        ...

    def verification_state(self, member_id: UUID, transaction: Transaction) -> VerificationState:
        """Return the state of the member's investor verification."""
        ...

    def display_names(
        self, member_ids: Collection[UUID], transaction: Transaction
    ) -> Mapping[UUID, str]:
        """Return the display name of each of the members that Accounts knows."""
        ...


class ProjectsReader[Transaction](Protocol):
    """What Funding reads from Projects."""

    def project_facts(self, project_id: UUID, transaction: Transaction) -> ProjectFacts | None:
        """Return the project's facts, or None when there is no such project."""
        ...


class ParticipationReader[Transaction](Protocol):
    """What Funding reads from Participation."""

    def role(
        self, member_id: UUID, project_id: UUID, transaction: Transaction
    ) -> ProjectRole | None:
        """Return the member's role on the project, or None when they have not joined it."""
        ...
