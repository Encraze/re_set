-- Deletes every pledge.
DROP INDEX IF EXISTS funding.ix_pledges_investor;
DROP INDEX IF EXISTS funding.ix_pledges_project_investor_created;
DROP INDEX IF EXISTS funding.uq_pledges_standing_investor_project;
DROP TABLE IF EXISTS funding.pledges;
-- No CASCADE: this fails if anything else has been added to the schema.
DROP SCHEMA IF EXISTS funding;
