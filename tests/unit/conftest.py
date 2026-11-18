"""Fixtures shared by the unit suite."""

from collections.abc import Iterator
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from portal.main import app


@pytest.fixture
def password_file(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """A database password file the settings read, so the boot check passes without a database."""
    path = tmp_path / "db_password"
    path.write_text("unit-test-password\n", encoding="utf-8")
    monkeypatch.setenv("PORTAL_DATABASE_PASSWORD_FILE", str(path))
    return path


@pytest.fixture
def client(password_file: Path) -> Iterator[TestClient]:
    """A client of the application, started through its lifespan."""
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()
