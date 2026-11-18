"""Alembic's environment: runs the migrations against the portal's database."""

from logging.config import fileConfig

from alembic import context
from sqlalchemy import create_engine, pool

from portal.config import Settings

config = context.config
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# Each module adds its tables' metadata here as it gains its first table.
target_metadata = None


def run_migrations_offline() -> None:
    """Emit the migrations as SQL, without a connection."""
    context.configure(
        url=Settings.from_env().database_url(),
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )
    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    """Apply the migrations over a connection to the database."""
    engine = create_engine(Settings.from_env().database_url(), poolclass=pool.NullPool)
    with engine.connect() as connection:
        context.configure(connection=connection, target_metadata=target_metadata)
        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
