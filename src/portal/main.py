"""The application's entry point: `uvicorn portal.main:app`."""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from portal.api import members, session_routes
from portal.api.problems import install_problem_responses
from portal.api.request_filter import RequestFilter
from portal.api.routes import router
from portal.api.sessions import SessionStore
from portal.config import Settings


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    """Fail the boot when a setting or a secret is missing."""
    settings = Settings.from_env()
    settings.database_url()
    app.state.public_origin = settings.public_origin()
    yield


app = FastAPI(
    title="re-set portal",
    lifespan=lifespan,
    openapi_url="/api/openapi.json",
    docs_url="/api/docs",
    redoc_url=None,
)
app.state.sessions = SessionStore()
app.include_router(router)
app.include_router(session_routes.router)
app.include_router(members.router)
app.add_middleware(RequestFilter)
install_problem_responses(app)
