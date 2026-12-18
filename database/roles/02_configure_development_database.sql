-- Run as a PostgreSQL administrator after 01_create_development_database.sql.
\connect nomoyra_grid_twin_dev

REVOKE ALL ON DATABASE nomoyra_grid_twin_dev FROM PUBLIC;
GRANT CONNECT ON DATABASE nomoyra_grid_twin_dev TO nomoyra_migrator;
GRANT CONNECT ON DATABASE nomoyra_grid_twin_dev TO nomoyra_app;

-- The migrator may assume the non-login owner role for schema changes.
ALTER ROLE nomoyra_migrator IN DATABASE nomoyra_grid_twin_dev
    SET role = nomoyra_owner;

ALTER SCHEMA public OWNER TO nomoyra_owner;
REVOKE CREATE ON SCHEMA public FROM PUBLIC;
GRANT USAGE ON SCHEMA public TO nomoyra_app;

-- Runtime application privileges. No CREATE/ALTER/DROP or DELETE grants.
GRANT SELECT, INSERT, UPDATE ON ALL TABLES IN SCHEMA public TO nomoyra_app;
GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA public TO nomoyra_app;

ALTER DEFAULT PRIVILEGES FOR ROLE nomoyra_owner IN SCHEMA public
    GRANT SELECT, INSERT, UPDATE ON TABLES TO nomoyra_app;
ALTER DEFAULT PRIVILEGES FOR ROLE nomoyra_owner IN SCHEMA public
    GRANT USAGE, SELECT ON SEQUENCES TO nomoyra_app;
