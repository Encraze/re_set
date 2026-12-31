"""The signed-in session, as the Web client reads it."""

from typing import Annotated

from fastapi import APIRouter, Depends, Response
from pydantic import BaseModel, Field

from portal.api.problems import documented_problems
from portal.api.request_filter import live_session
from portal.api.sessions import LiveSession

router = APIRouter(prefix="/api", tags=["session"])


class Session(BaseModel):
    """What the Web client needs from the session."""

    state_token: str = Field(serialization_alias="stateToken")


@router.get("/session", operation_id="getSession", responses=documented_problems(401, 500))
def read_session(
    response: Response, session: Annotated[LiveSession, Depends(live_session)]
) -> Session:
    """Read the session's state-change token, which goes in X-State-Token on every write."""
    response.headers["Cache-Control"] = "no-store"
    return Session(state_token=session.state_token)
