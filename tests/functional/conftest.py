"""Fixtures for the functional tests, which drive Chromium against the running stack."""

import os

import pytest


@pytest.fixture(scope="session")
def base_url() -> str:
    """Where the portal answers: the compose stack's proxy, unless PORTAL_BASE_URL names another."""
    return os.environ.get("PORTAL_BASE_URL", "http://localhost")
