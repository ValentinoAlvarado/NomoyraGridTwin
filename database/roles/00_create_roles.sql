-- Run once as a PostgreSQL administrator, connected to database "postgres".
-- Passwords are intentionally not stored in this file or in version control.

DO $$
BEGIN
    IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'nomoyra_owner') THEN
        CREATE ROLE nomoyra_owner
            NOLOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOREPLICATION NOBYPASSRLS;
    END IF;

    IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'nomoyra_migrator') THEN
        CREATE ROLE nomoyra_migrator
            LOGIN INHERIT NOSUPERUSER NOCREATEDB NOCREATEROLE NOREPLICATION NOBYPASSRLS;
    END IF;

    IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'nomoyra_app') THEN
        CREATE ROLE nomoyra_app
            LOGIN INHERIT NOSUPERUSER NOCREATEDB NOCREATEROLE NOREPLICATION NOBYPASSRLS;
    END IF;
END
$$;

GRANT nomoyra_owner TO nomoyra_migrator;
