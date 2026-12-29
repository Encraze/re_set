"""Queries on `accounts.profile`, inside the transaction the caller opened."""

from sqlalchemy import func, select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from portal.accounts.member_id import new_member_id
from portal.accounts.models import MemberIdExhaustedError, Profile, ProfileRow

# The first draw and five more.
DRAWS = 6


def find_profile(session: Session, subject: str) -> Profile | None:
    """Return the subject's profile, or None where there is none."""
    row = session.scalar(select(ProfileRow).where(ProfileRow.subject == subject))
    if row is None:
        return None
    return Profile(member_id=row.member_id, display_name=row.display_name or None)


def ensure_profile(session: Session, subject: str) -> Profile:
    """Return the subject's profile, inserting it first where there is none.

    Raises:
        MemberIdExhaustedError: every drawn member id belongs to another profile.

    """
    for _ in range(DRAWS):
        # With no conflict target, a taken subject and a taken member id both insert nothing,
        # and an uncommitted insert of either is waited for. The read tells the two apart.
        session.execute(
            insert(ProfileRow)
            .values(
                subject=subject,
                member_id=new_member_id(),
                version=1,
                created_at=func.now(),
                changed_at=func.now(),
            )
            .on_conflict_do_nothing()
        )
        profile = find_profile(session, subject)
        if profile is not None:
            return profile
    raise MemberIdExhaustedError(f"no free member id in {DRAWS} draws")
