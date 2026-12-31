"""Every error as an RFC 9457 problem response carrying the request's correlation id."""

import logging
import re
from collections.abc import Mapping
from dataclasses import dataclass
from http import HTTPStatus
from typing import Any
from uuid import uuid4

from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
from starlette.exceptions import HTTPException
from starlette.requests import Request
from starlette.types import ASGIApp, Message, Receive, Scope, Send

CORRELATION_HEADER = "X-Request-ID"
MEDIA_TYPE = "application/problem+json"

# Anything else could forge a log line or fill it.
_USABLE_ID = re.compile(r"[A-Za-z0-9._-]{1,128}")

_logger = logging.getLogger("portal.api")


class Problem(BaseModel):
    """The body of every error answer."""

    type: str
    title: str
    status: int
    correlation_id: str = Field(serialization_alias="correlationId")


@dataclass(frozen=True)
class ProblemType:
    """A kind of error the API answers: its stable name, its title and its status."""

    name: str
    title: str
    status: int


UNEXPECTED = ProblemType("unexpected-error", "Something went wrong on our side.", 500)
INVALID_REQUEST = ProblemType("invalid-request", "Some fields of the request are not valid.", 422)


def problem_response(
    request: Request,
    problem: ProblemType,
    *,
    extra: Mapping[str, Any] | None = None,
    headers: Mapping[str, str] | None = None,
) -> JSONResponse:
    """Build the response for a problem, with any extra members beside the four."""
    body = Problem(
        type=problem.name,
        title=problem.title,
        status=problem.status,
        correlation_id=correlation_id(request),
    ).model_dump(by_alias=True)
    return JSONResponse(
        {**body, **(extra or {})},
        status_code=problem.status,
        headers=headers,
        media_type=MEDIA_TYPE,
    )


def documented_problems(*statuses: int) -> dict[int | str, dict[str, Any]]:
    """Describe the problem responses of a route for the OpenAPI document."""
    schema = Problem.model_json_schema(mode="serialization")
    return {
        status: {
            "description": HTTPStatus(status).phrase,
            "content": {MEDIA_TYPE: {"schema": schema}},
        }
        for status in statuses
    }


def correlation_id(request: Request) -> str:
    """Return the correlation id the request carries through the application."""
    value: str = request.state.correlation_id
    return value


class _ErrorBoundary:
    """Gives each request its correlation id, and answers an error nothing else handled."""

    def __init__(self, app: ASGIApp) -> None:
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return
        request = Request(scope)
        sent = request.headers.get(CORRELATION_HEADER, "")
        request.state.correlation_id = sent if _USABLE_ID.fullmatch(sent) else str(uuid4())
        started = False

        async def watched_send(message: Message) -> None:
            nonlocal started
            started = True
            await send(message)

        try:
            await self.app(scope, receive, watched_send)
        except Exception:
            if started:
                # Too late to answer: the server logs it and drops the connection.
                raise
            _logger.exception("unexpected error, correlation id %s", correlation_id(request))
            await problem_response(request, UNEXPECTED)(scope, receive, send)


async def _http_error(request: Request, error: Exception) -> JSONResponse:
    assert isinstance(error, HTTPException)  # noqa: S101  (narrows the registered type)
    status = HTTPStatus(error.status_code)
    name = status.phrase.lower().replace(" ", "-")
    problem = ProblemType(name, status.phrase, error.status_code)
    return problem_response(request, problem, headers=error.headers)


async def _validation_error(request: Request, error: Exception) -> JSONResponse:
    assert isinstance(error, RequestValidationError)  # noqa: S101  (narrows the registered type)
    # The first part of a location says where the field was: body, query, path or header.
    errors = [
        {"field": ".".join(map(str, one["loc"][1:])), "message": one["msg"]}
        for one in error.errors()
    ]
    return problem_response(request, INVALID_REQUEST, extra={"errors": errors})


def install_problem_responses(app: FastAPI) -> None:
    """Answer every error of the application as a problem.

    Call it after every other middleware is added, so that their errors are answered too.
    """
    app.add_exception_handler(HTTPException, _http_error)
    app.add_exception_handler(RequestValidationError, _validation_error)
    app.add_middleware(_ErrorBoundary)
