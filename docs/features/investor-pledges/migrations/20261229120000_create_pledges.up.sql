-- Staged design for investor-pledges. Not applied from here; see ../data-model.md.
CREATE SCHEMA IF NOT EXISTS funding;

-- project_id and investor_id point at other modules' data, so they carry no foreign key.
CREATE TABLE IF NOT EXISTS funding.pledges (
    id               UUID          PRIMARY KEY DEFAULT gen_random_uuid(),
    project_id       UUID          NOT NULL,
    investor_id      UUID          NOT NULL,
    amount           NUMERIC(15,0) NOT NULL,
    currency         VARCHAR(3)    NOT NULL,
    version          INTEGER       NOT NULL,
    created_at       TIMESTAMPTZ   NOT NULL DEFAULT now(),
    last_changed_at  TIMESTAMPTZ   NOT NULL DEFAULT now(),
    withdrawn_at     TIMESTAMPTZ,
    withdrawal_cause VARCHAR(32)
);

-- One standing pledge per investor and project (AC-03).
CREATE UNIQUE INDEX IF NOT EXISTS uq_pledges_standing_investor_project
    ON funding.pledges (investor_id, project_id)
    WHERE withdrawn_at IS NULL;

-- Total, last-changed date, the idea owner's list and an investor's own latest pledge.
CREATE INDEX IF NOT EXISTS ix_pledges_project_investor_created
    ON funding.pledges (project_id, investor_id, created_at DESC);

-- All pledges of one investor, withdrawn ones included, for the rate limit (AC-23).
CREATE INDEX IF NOT EXISTS ix_pledges_investor
    ON funding.pledges (investor_id);
