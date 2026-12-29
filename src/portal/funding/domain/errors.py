"""Funding's business errors. No message names an amount."""

from __future__ import annotations

from typing import TYPE_CHECKING, ClassVar

if TYPE_CHECKING:
    from portal.funding.domain.pledge import Pledge


class FundingError(Exception):
    """A rule of Funding refused the action."""

    message: ClassVar[str]

    def __init__(self) -> None:
        """Carry the fixed message of the error's class."""
        super().__init__(self.message)


class InvalidAmountError(FundingError):
    """The amount is not a whole number in the allowed range."""

    message = "The amount must be a whole number of at least one in the project's currency"


class PledgeExistsError(FundingError):
    """The investor already has a standing pledge on the project."""

    message = "An investor holds one pledge per project"

    def __init__(self, pledge: Pledge) -> None:
        """Keep the existing pledge, so that the investor can be offered to change it."""
        super().__init__()
        self.pledge = pledge


class PledgeChangedError(FundingError):
    """The pledge was changed or withdrawn since the investor saw it."""

    message = "Your pledge has changed since you opened this page"

    def __init__(self, pledge: Pledge) -> None:
        """Keep the pledge as it is now."""
        super().__init__()
        self.pledge = pledge


class TooManyPledgeChangesError(FundingError):
    """The investor reached the limit of accepted makings and changes per minute."""

    message = "Too many changes, wait a minute and try again"


class NotAllowedError(FundingError):
    """The person may not do this."""

    message = "You are not allowed to do this"


class PledgeNotFoundError(FundingError):
    """There is no such pledge."""

    message = "This pledge does not exist"


class ProjectNotFoundError(FundingError):
    """There is no such project, or the person may not see it."""

    message = "This project does not exist"
