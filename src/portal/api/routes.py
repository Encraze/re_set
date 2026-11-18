"""Liveness and readiness routes, which the compose healthcheck and the smoke script probe."""

from typing import Annotated

from fastapi import APIRouter, Depends, Response, status

from portal.db import database_is_ready

router = APIRouter(prefix="/api", tags=["health"])


@router.get("/health")
def health() -> dict[str, str]:
    """Liveness: the process is up and answering."""
    return {"status": "ok"}


@router.get("/health/ready")
def ready(
    response: Response, database_ready: Annotated[bool, Depends(database_is_ready)]
) -> dict[str, str]:
    """Readiness: the application can reach its database."""
    if not database_ready:
        response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE
        return {"status": "unavailable"}
    return {"status": "ok"}
