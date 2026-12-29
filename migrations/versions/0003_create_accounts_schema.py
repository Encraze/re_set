"""Create the schema `accounts` with the profile, session and sign-in attempt tables.

Promotes the staged SQL of spec 0001. The downgrade drops the tables and their rows.

Revision ID: 0003
Revises: 0001
Create Date: 2026-12-29
"""

from collections.abc import Sequence

from alembic import op

revision: str = "0003"
down_revision: str | None = "0001"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.execute("CREATE SCHEMA accounts")
    op.execute(
        """
        CREATE TABLE accounts.profile (
            id           uuid        NOT NULL DEFAULT gen_random_uuid(),
            subject      text        NOT NULL,
            member_id    text        NOT NULL,
            display_name text        NOT NULL DEFAULT '',
            version      integer     NOT NULL,
            created_at   timestamptz NOT NULL,
            changed_at   timestamptz NOT NULL,
            CONSTRAINT profile_pkey PRIMARY KEY (id),
            CONSTRAINT profile_subject_key UNIQUE (subject),
            CONSTRAINT profile_member_id_key UNIQUE (member_id)
        )
        """
    )
    op.execute(
        """
        CREATE TABLE accounts.session (
            session_hash varchar(64) NOT NULL,
            subject      text        NOT NULL,
            state_token  text        NOT NULL,
            created_at   timestamptz NOT NULL,
            last_seen_at timestamptz NOT NULL,
            CONSTRAINT session_pkey PRIMARY KEY (session_hash),
            CONSTRAINT session_session_hash_hex CHECK (session_hash ~ '^[0-9a-f]{64}$')
        )
        """
    )
    op.execute(
        """
        CREATE TABLE accounts.sign_in_attempt (
            state         text        NOT NULL,
            nonce         text        NOT NULL,
            pkce_verifier text        NOT NULL,
            return_path   text        NOT NULL,
            created_at    timestamptz NOT NULL,
            CONSTRAINT sign_in_attempt_pkey PRIMARY KEY (state)
        )
        """
    )


def downgrade() -> None:
    op.execute("DROP TABLE accounts.sign_in_attempt")
    op.execute("DROP TABLE accounts.session")
    op.execute("DROP TABLE accounts.profile")
    op.execute("DROP SCHEMA accounts")
