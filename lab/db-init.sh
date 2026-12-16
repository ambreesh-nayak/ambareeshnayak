#!/usr/bin/env sh
# Sourced by the official image entrypoint for a new volume only.
psql -v ON_ERROR_STOP=1 --username "$POSTGRES_USER" --dbname "$POSTGRES_DB" <<'SQL'
\getenv app_password PHONE_DB_PASSWORD
CREATE ROLE phone_lab LOGIN PASSWORD :'app_password'
    NOSUPERUSER NOCREATEDB NOCREATEROLE NOINHERIT;
REVOKE ALL ON DATABASE phone_lab FROM PUBLIC;
GRANT CONNECT ON DATABASE phone_lab TO phone_lab;
CREATE SCHEMA lab;
CREATE TABLE lab.counts (
    singleton boolean PRIMARY KEY DEFAULT true CHECK (singleton),
    passed bigint NOT NULL DEFAULT 0 CHECK (passed >= 0),
    failed bigint NOT NULL DEFAULT 0 CHECK (failed >= 0)
);
INSERT INTO lab.counts DEFAULT VALUES;
GRANT USAGE ON SCHEMA lab TO phone_lab;
GRANT SELECT (singleton, passed, failed), UPDATE (passed, failed)
    ON lab.counts TO phone_lab;
SQL
