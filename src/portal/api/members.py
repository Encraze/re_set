"""The signed-in member, as the Web client reads them."""

from typing import Annotated

from fastapi import APIRouter, Depends, Response
from pydantic import BaseModel, Field

from portal import accounts
from portal.api.problems import documented_problems
from portal.api.request_filter import live_session
from portal.api.sessions import LiveSession

router = APIRouter(prefix="/api/members", tags=["members"])


class Member(BaseModel):
    """What the Web client needs to know about the signed-in member."""

    display_name: str = Field(serialization_alias="displayName")
    member_id: str = Field(serialization_alias="memberId")


@router.get("/me", operation_id="getCurrentMember", responses=documented_problems(401, 500))
def read_current_member(
    response: Response, session: Annotated[LiveSession, Depends(live_session)]
) -> Member:
    """Read the signed-in member's display name, empty until they set one, and member id."""
    profile = accounts.read_member(session.subject)
    response.headers["Cache-Control"] = "no-store"
    return Member(display_name=profile.display_name or "", member_id=profile.member_id)
