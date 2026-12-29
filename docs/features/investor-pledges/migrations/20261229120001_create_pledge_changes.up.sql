-- Staged design for investor-pledges. Not applied from here; see ../data-model.md.
-- The append-only change journal (ADR 0002). Rows are never updated.
CREATE TABLE IF NOT EXISTS funding.pledge_changes (
    id               UUID          PRIMARY KEY DEFAULT gen_random_uuid(),
    pledge_id        UUID          NOT NULL REFERENCES funding.pledges (id),
    pledge_version   INTEGER       NOT NULL,
    kind             VARCHAR(16)   NOT NULL,
    amount           NUMERIC(15,0) NOT NULL,
    withdrawal_cause VARCHAR(32),
    created_at       TIMESTAMPTZ   NOT NULL DEFAULT now()
);

-- One entry per version of a pledge. Also the index on the foreign key.
CREATE UNIQUE INDEX IF NOT EXISTS uq_pledge_changes_pledge_version
    ON funding.pledge_changes (pledge_id, pledge_version);
