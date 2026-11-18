"""The application's entry point: `uvicorn portal.main:app`."""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from portal.api.routes import router
from portal.config import Settings


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    """Fail the boot when a setting or a secret is missing."""
    Settings.from_env().database_url()
    yield


app = FastAPI(
    title="re-set portal",
    lifespan=lifespan,
    openapi_url="/api/openapi.json",
    docs_url="/api/docs",
    redoc_url=None,
)
app.include_router(router)
