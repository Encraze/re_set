"""The application boots and answers its liveness and readiness routes."""

from pathlib import Path
from typing import NoReturn

import pytest
from fastapi.testclient import TestClient

from portal import db
from portal.config import ConfigError, Settings
from portal.db import database_is_ready
from portal.main import app


def test_health_answers_ok(client: TestClient) -> None:
    response = client.get("/api/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


@pytest.mark.parametrize(("database_ready", "status"), [(True, 200), (False, 503)])
def test_readiness_follows_the_database(
    client: TestClient, database_ready: bool, status: int
) -> None:
    app.dependency_overrides[database_is_ready] = lambda: database_ready

    response = client.get("/api/health/ready")

    assert response.status_code == status


def test_database_url_reads_the_password_from_its_file(password_file: Path) -> None:
    url = Settings.from_env().database_url()

    assert url == "postgresql+psycopg://portal:unit-test-password@localhost:5432/portal"


@pytest.mark.parametrize("content", [None, ""])
def test_missing_or_empty_secret_fails_the_boot(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, content: str | None
) -> None:
    path = tmp_path / "db_password"
    if content is not None:
        path.write_text(content, encoding="utf-8")
    monkeypatch.setenv("PORTAL_DATABASE_PASSWORD_FILE", str(path))

    with pytest.raises(ConfigError):
        Settings.from_env().database_url()


def test_malformed_port_fails_the_boot(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("PORTAL_DATABASE_PORT", "not-a-port")

    with pytest.raises(ConfigError):
        Settings.from_env()


class _UnreachableEngine:
    def connect(self) -> NoReturn:
        raise OSError("connection refused")


def test_database_is_not_ready_when_unreachable(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(db, "engine", _UnreachableEngine)

    assert db.database_is_ready() is False
