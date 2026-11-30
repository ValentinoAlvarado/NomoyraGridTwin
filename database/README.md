# Database

PostgreSQL is the canonical relational store. The Platform API currently has an initial registry and measurement-event schema with Alembic migrations.

## Development database roles

Use a separate development database named `nomoyra_grid_twin_dev`. Do not point the first migration at an existing `nomoyra_grid_twin` database until its schema, ownership and contents have been inspected.

Provision three separate roles:

| Role | Login | Purpose |
|---|---|---|
| `nomoyra_owner` | No | Owns the database schema and objects |
| `nomoyra_migrator` | Yes | Runs Alembic; session role is set to `nomoyra_owner` |
| `nomoyra_app` | Yes | Runtime API access; DML only, no schema changes |

Run the scripts in order as a PostgreSQL administrator:

1. `roles/00_create_roles.sql`
2. `roles/01_create_development_database.sql`
3. `roles/02_configure_development_database.sql`

Example from PowerShell (adjust the PostgreSQL client path/PATH if required):

```powershell
psql -U postgres -d postgres -f database/roles/00_create_roles.sql
psql -U postgres -d postgres -f database/roles/01_create_development_database.sql
psql -U postgres -d postgres -f database/roles/02_configure_development_database.sql
```

The scripts do not contain passwords. After creating the roles, set credentials interactively in `psql`:

```sql
\password nomoyra_migrator
\password nomoyra_app
```

Use different strong passwords and keep them in a local secret manager or protected `.env` file. Never commit the actual `.env`.

## Platform API connection separation

- `DATABASE_URL` must authenticate as `nomoyra_app`. It is used by the running API and must not have DDL permissions.
- `MIGRATION_DATABASE_URL` must authenticate as `nomoyra_migrator`. Alembic requires this variable and fails closed if it is missing.
- The migrator membership sets its session role to `nomoyra_owner`, so new tables are owned by the non-login owner and default application grants apply.

`services/platform-api/.env.example` uses the development database and contains placeholders only.

## Security and migration rules

- Never run the API as the PostgreSQL superuser.
- Never run migrations through the runtime application credentials.
- Do not grant the application role CREATE, ALTER, DROP, superuser, role-management or database-creation privileges.
- PostgreSQL Row-Level Security is enabled on `sites`, `assets`, `devices`, `signals` and `measurement_events`. Policies require the transaction-local `nomoyra.tenant_id` setting supplied by the API from the verified RS256 principal. SQLAlchemy reapplies it at every transaction start; missing context denies row visibility and writes.
- Composite tenant/site foreign keys ensure records cannot reference a site, asset, device or signal belonging to another tenant/site.
- These controls are exercised on an ephemeral PostgreSQL 17 instance in CI. On 2026-11-29, the developer's dedicated local database `nomoyra_grid_twin_dev` was migrated successfully through `0003_tenant_integrity_rls`. Verification confirmed RLS enabled on `sites`, `assets`, `devices`, `signals` and `measurement_events`, with one `FOR ALL` tenant policy per table. The original `nomoyra_grid_twin` database was not targeted. Local runtime-role DDL-denial and end-to-end API tests remain pending.
- The old local `database/sql/01_grafana_reader_permissions.sql` remains unapproved and is not part of this database baseline. It assumes `postgres` as default object owner and grants broad read permissions; do not execute it.

## Current persistence scope

The initial schema stores Site, Asset, Device, Signal and normalized MeasurementEvent records. Measurement events are indexed by tenant/site/asset/signal and acquisition time, but are not yet time-partitioned. Partitioning, compression, retention and archival must be sized from expected telemetry rate and retention requirements before production.
