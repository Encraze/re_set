"""Settings read once from the environment at start.

Environment variables carry no secret value: a secret is named by the path of the file that
holds it, and reading a missing or empty secret file fails the boot.
"""

import os
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import urlsplit

DEFAULT_PORTS = {"http": 80, "https": 443}


class ConfigError(RuntimeError):
    """A setting or a secret the application needs is missing or malformed."""


def _read_secret(path: Path) -> str:
    try:
        value = path.read_text(encoding="utf-8").strip()
    except OSError as exc:
        raise ConfigError(f"secret file {path} cannot be read") from exc
    if not value:
        raise ConfigError(f"secret file {path} is empty")
    return value


@dataclass(frozen=True)
class Settings:
    """Where the portal is reached, where its database is, and the file holding its password."""

    database_host: str
    database_port: int
    database_name: str
    database_user: str
    database_password_file: Path
    public_url: str

    @classmethod
    def from_env(cls) -> "Settings":
        """Read the settings, with defaults for a developer machine running the compose stack."""
        port = os.environ.get("PORTAL_DATABASE_PORT", "5432")
        if not port.isdigit():
            raise ConfigError("PORTAL_DATABASE_PORT is not a port number")
        return cls(
            database_host=os.environ.get("PORTAL_DATABASE_HOST", "localhost"),
            database_port=int(port),
            database_name=os.environ.get("PORTAL_DATABASE_NAME", "portal"),
            database_user=os.environ.get("PORTAL_DATABASE_USER", "portal"),
            database_password_file=Path(
                os.environ.get("PORTAL_DATABASE_PASSWORD_FILE", ".secrets/db_password")
            ),
            public_url=os.environ.get("PORTAL_PUBLIC_URL", "http://localhost"),
        )

    def public_origin(self) -> str:
        """Return the origin of the portal's public URL, written as a browser sends it."""
        try:
            url = urlsplit(self.public_url)
            host, port = url.hostname, url.port
        except ValueError as exc:
            raise ConfigError("PORTAL_PUBLIC_URL is not a URL") from exc
        if url.scheme not in DEFAULT_PORTS or not host:
            raise ConfigError("PORTAL_PUBLIC_URL is not an http or https URL")
        if ":" in host:
            host = f"[{host}]"
        if port is None or port == DEFAULT_PORTS[url.scheme]:
            return f"{url.scheme}://{host}"
        return f"{url.scheme}://{host}:{port}"

    def database_url(self) -> str:
        """Build the SQLAlchemy URL of the portal's database, reading the password from its file."""
        password = _read_secret(self.database_password_file)
        from sqlalchemy import URL

        return URL.create(
            "postgresql+psycopg",
            username=self.database_user,
            password=password,
            host=self.database_host,
            port=self.database_port,
            database=self.database_name,
        ).render_as_string(hide_password=False)
