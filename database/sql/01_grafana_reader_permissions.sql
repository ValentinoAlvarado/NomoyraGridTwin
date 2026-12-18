GRANT CONNECT ON DATABASE nomoyra_grid_twin
TO grafana_reader;

GRANT USAGE ON SCHEMA public
TO grafana_reader;

GRANT SELECT ON ALL TABLES IN SCHEMA public
TO grafana_reader;

ALTER DEFAULT PRIVILEGES
FOR ROLE postgres
IN SCHEMA public
GRANT SELECT ON TABLES TO grafana_reader;