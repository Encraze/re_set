-- Runs once, when the database server's data directory is first created. The portal's own
-- database and role come from POSTGRES_DB and POSTGRES_USER; this adds the identity provider's
-- separate database and role, with the password read from its secret file.
\set keycloak_password `cat /run/secrets/keycloak_db_password`
CREATE ROLE keycloak LOGIN PASSWORD :'keycloak_password';
CREATE DATABASE keycloak OWNER keycloak;
