"""Fakes of what Funding reads from Accounts, Projects and Participation.

Each fake records, in `transactions`, the transaction of every read, so that a test can check
that a use case read inside its own.
"""

from collections.abc import Collection, Mapping
from uuid import UUID

from portal.funding.domain.readers import ProjectFacts, ProjectRole, VerificationState


class FakeAccounts:
    """Accounts held in memory; an unknown member is unverified and not an administrator."""

    def __init__(
        self,
        administrators: Collection[UUID] = (),
        verifications: Mapping[UUID, VerificationState] | None = None,
        names: Mapping[UUID, str] | None = None,
    ) -> None:
        """Start with the given members."""
        self.administrators = set(administrators)
        self.verifications = dict(verifications or {})
        self.names = dict(names or {})
        self.transactions: list[object] = []

    def is_administrator(self, member_id: UUID, transaction: object) -> bool:
        """Tell whether the member is an administrator."""
        self.transactions.append(transaction)
        return member_id in self.administrators

    def verification_state(self, member_id: UUID, transaction: object) -> VerificationState:
        """Return the state of the member's investor verification."""
        self.transactions.append(transaction)
        return self.verifications.get(member_id, VerificationState.NONE)

    def display_names(
        self, member_ids: Collection[UUID], transaction: object
    ) -> Mapping[UUID, str]:
        """Return the display name of each of the members that is known."""
        self.transactions.append(transaction)
        return {member: self.names[member] for member in member_ids if member in self.names}


class FakeProjects:
    """Projects held in memory."""

    def __init__(self, projects: Mapping[UUID, ProjectFacts] | None = None) -> None:
        """Start with the given projects."""
        self.projects = dict(projects or {})
        self.transactions: list[object] = []

    def project_facts(self, project_id: UUID, transaction: object) -> ProjectFacts | None:
        """Return the project's facts, or None when there is no such project."""
        self.transactions.append(transaction)
        return self.projects.get(project_id)


class FakeParticipation:
    """Roles held in memory, keyed by member and project."""

    def __init__(self, roles: Mapping[tuple[UUID, UUID], ProjectRole] | None = None) -> None:
        """Start with the given roles."""
        self.roles = dict(roles or {})
        self.transactions: list[object] = []

    def role(self, member_id: UUID, project_id: UUID, transaction: object) -> ProjectRole | None:
        """Return the member's role on the project, or None when they have not joined it."""
        self.transactions.append(transaction)
        return self.roles.get((member_id, project_id))
