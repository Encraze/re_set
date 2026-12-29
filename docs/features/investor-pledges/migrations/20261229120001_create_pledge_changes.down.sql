-- Deletes the whole change journal.
DROP INDEX IF EXISTS funding.uq_pledge_changes_pledge_version;
DROP TABLE IF EXISTS funding.pledge_changes;
