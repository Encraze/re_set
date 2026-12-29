"""The profile's mapping to its table, the module's profile object and its typed errors."""

from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

from sqlalchemy import DateTime, Text, text
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    """The base of Accounts' mappings."""


class ProfileRow(Base):
    """A row of `accounts.profile`; it never leaves the module."""

    __tablename__ = "profile"
    __table_args__ = ({"schema": "accounts"},)

    id: Mapped[UUID] = mapped_column(primary_key=True, server_default=text("gen_random_uuid()"))
    subject: Mapped[str] = mapped_column(Text, unique=True)
    member_id: Mapped[str] = mapped_column(Text, unique=True)
    display_name: Mapped[str] = mapped_column(Text, server_default=text("''"))
    version: Mapped[int] = mapped_column()
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    changed_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))

    __mapper_args__ = {"version_id_col": version}  # noqa: RUF012  (SQLAlchemy's attribute)


@dataclass(frozen=True)
class Profile:
    """A member as others know them."""

    member_id: str
    display_name: str | None

    @property
    def complete(self) -> bool:
        """Whether the display name is set."""
        return self.display_name is not None


class AccountsError(Exception):
    """A request Accounts cannot serve. Its message never holds an identity value."""


class MemberNotFoundError(AccountsError):
    """The subject has no profile."""


class MemberIdExhaustedError(AccountsError):
    """Every member id drawn for a new profile was already taken."""


class ProfileStoreError(AccountsError):
    """The database failed while a profile was read or written."""
