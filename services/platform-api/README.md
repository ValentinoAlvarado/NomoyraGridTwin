# Platform API — Registry vertical slice

FastAPI service for the initial Nomoyra registries: Site, Asset, Device and Signal. This is the first functional backend slice, not yet the complete platform backend.

## Endpoints

- `GET /health/live` — process liveness.
- `GET /health/ready` — database connectivity.
- `POST /v1/sites`, `GET /v1/sites`.
- `POST /v1/assets`, `GET /v1/assets`, `GET /v1/assets/{asset_id}`.
- `POST /v1/devices`, `GET /v1/devices`.
- `POST /v1/signals`, `GET /v1/signals`.
- `POST /v1/measurements` — authenticated telemetry/event ingestion with canonical validation.
- `GET /v1/measurements` — tenant/site-scoped historical query with time filters.

Writes and reads require authentication. Tokens are verified as RS256 JWTs against a configured public key, issuer and audience. Claims must include `sub`, `tenant_id`, `roles`, and (for site-scoped roles) `site_ids`. Tenant scope is derived from the signed principal; the API does not trust a caller-supplied tenant_id.

## Local setup (PowerShell)

From repository root, use the repository's existing PyCharm environment `.venv`. Do not create a second environment for this service:

```powershell
.\.venv\Scripts\Activate.ps1
python --version
python -m pip install -r services/platform-api/requirements-dev.txt
```

The active interpreter must resolve to `.venv\Scripts\python.exe`. Avoid invoking the global `pip` executable; use `python -m pip` from the activated environment. Preserve the project's existing ML/GPU packages (including its selected PyTorch CUDA build).

Before configuring the API, review and run the development role/database scripts in [`database/roles/`](../../database/README.md) against a new, dedicated development database. The example database is `nomoyra_grid_twin_dev`; do not run the create-database script if that database already exists without first inspecting it.

Edit `services/platform-api/.env` with two separate PostgreSQL URLs: `DATABASE_URL` for the runtime API role (`nomoyra_app`) and `MIGRATION_DATABASE_URL` for Alembic (`nomoyra_migrator`). Give the runtime role DML only; the migration role receives schema-change privileges through the dedicated owner role. Also configure the identity-provider issuer/audience and a local path to its RS256 public key. Do not commit `.env`, private keys or database passwords.

Set role passwords interactively in `psql` using `\password nomoyra_migrator` and `\password nomoyra_app`; never put passwords in the SQL scripts.

The database and roles must be provisioned separately. Do not point either URL at an existing database until its schema, ownership and contents have been inspected. Do not use the PostgreSQL superuser as the runtime or migration role. Alembic intentionally fails closed if `MIGRATION_DATABASE_URL` is absent.

Apply the migration from the repository root with the same active environment:

```powershell
$env:PYTHONPATH = Join-Path $PWD "services\platform-api"
python -m alembic -c services/platform-api/alembic.ini upgrade head
```

Start the API:

```powershell
$env:PYTHONPATH = Join-Path $PWD "services\platform-api"
python -m uvicorn app.main:app --reload
```

Open `http://127.0.0.1:8000/docs`. Protected endpoints return 503 until JWT verification is configured and 401 when a valid bearer token is absent. In development the API CORS allowlist is restricted to `http://127.0.0.1:5173` and `http://localhost:5173`; non-development environments must set exact `CORS_ALLOWED_ORIGINS`, and wildcard/malformed origins are rejected. This is fail-closed behavior; there is no anonymous write mode or hardcoded development token.

## Local PostgreSQL verification

After applying migrations, verify the runtime role before starting the API:

```powershell
$env:PYTHONPATH = Join-Path $PWD "services\\platform-api"
python services/platform-api/scripts/verify_local_postgres.py
```

The smoke check requires `DATABASE_URL` to target exactly `nomoyra_grid_twin_dev` and authenticate as `nomoyra_app`. It checks the role's effective privileges, RLS and policies on all five protected tables, tenant visibility with and without a tenant context, and runtime DDL denial. Its synthetic Site row is inserted inside a transaction that is always rolled back.

Run the local API test suite:

```powershell
python -m pytest services/platform-api/tests -q
```

For the health checks, start Uvicorn in one terminal and request `/health/live` and `/health/ready` from another. JWT-protected registry/measurement routes remain unavailable until a real identity-provider public key, issuer and audience are configured.

## Canonical contracts

Every Site, Asset, Device and Signal response is checked against the shared JSON Schema package in `packages/contracts/schemas/nomoyra-contracts.schema.json`. Contract failures return 422.

## Security and scope boundaries

- Queries are tenant-filtered and site-scoped for non-admin roles.
- Parent asset, device/asset and signal/asset relationships are checked against the same tenant and site.
- Connection and credential fields are references to protected configuration/secrets, never raw passwords, tokens, IP credentials or private keys.
- Tenant scope is derived only from the verified RS256 principal and applied transaction-locally to PostgreSQL with `set_config('nomoyra.tenant_id', ..., true)`. PostgreSQL Row-Level Security policies cover sites, assets, devices, signals and measurement events.
- Composite tenant/site foreign keys prevent child records from referencing a parent object in another tenant or site. The runtime role is neither a table owner nor a `BYPASSRLS` role.
- Production identity-provider integration, audit-event persistence, rate limiting, key rotation, field-level policy and formal security review remain required before production.
- The API registers metadata and accepts normalized measurement events from an authenticated ingestion client. It does not open Modbus/CAN connections, poll physical devices, operate an Edge buffer or dispatch device commands. The initial measurement table is not yet time-partitioned; partitioning/retention must be designed from measured volume and retention requirements.

## Tests

```powershell
python -m pytest services/platform-api/tests -q
```

Tests use isolated in-memory SQLite for endpoint behavior and a temporary SQLite file for Alembic upgrade/downgrade validation. Platform API CI additionally provisions disposable PostgreSQL 17, applies migrations using the migrator role, and validates tenant isolation, composite foreign keys, and runtime-role DDL denial. Local PostgreSQL integration is a separate development verification step; run it only against the dedicated `nomoyra_grid_twin_dev` database.
