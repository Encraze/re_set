"""The one SQLAlchemy engine of the application, shared by every module's repositories."""

from functools import lru_cache

from sqlalchemy import Engine, create_engine, text

from portal.config import Settings


@lru_cache(maxsize=1)
def engine() -> Engine:
    """Return the engine for the portal's database, created on first use."""
    return create_engine(Settings.from_env().database_url(), pool_pre_ping=True)


def database_is_ready() -> bool:
    """Whether the database answers a trivial query."""
    try:
        with engine().connect() as connection:
            connection.execute(text("SELECT 1"))
    except Exception:
        return False
    return True
