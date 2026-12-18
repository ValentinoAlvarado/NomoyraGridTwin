"""PostgreSQL-only isolation/integrity tests against the disposable CI service."""

import os
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import text
from sqlalchemy.exc import DBAPIError

from app.core import Principal, get_current_principal, get_engine, get_session_factory, get_settings
from app.main import app


pytestmark = pytest.mark.skipif(
    os.getenv("NOMOYRA_POSTGRES_INTEGRATION") != "1",
    reason="requires the disposable PostgreSQL 17 CI service",
)

principal_state = {"value": None}


def clear_engine_caches() -> None:
    get_session_factory.cache_clear()
    get_engine.cache_clear()
    get_settings.cache_clear()


def test_postgres_rls_composite_integrity_and_runtime_privileges():
    clear_engine_caches()
    tenant_a = uuid4()
    tenant_b = uuid4()
    principal_state["value"] = Principal(
        subject="ci-operator-a",
        tenant_id=tenant_a,
        roles=frozenset({"tenant_admin", "site_admin", "energy_engineer", "ot_engineer"}),
        site_ids=frozenset({"*"}),
    )
    app.dependency_overrides[get_current_principal] = lambda: principal_state["value"]

    try:
        with TestClient(app) as client:
            created_a = client.post("/v1/sites", json={
                "name": "Tenant A CI Site",
                "timezone": "America/Lima",
                "profile": "NG-DEMO-165",
            })
            assert created_a.status_code == 201, created_a.text
            site_a = created_a.json()
            assert len(client.get("/v1/sites").json()) == 1

            principal_state["value"] = Principal(
                subject="ci-operator-b",
                tenant_id=tenant_b,
                roles=frozenset({"tenant_admin"}),
                site_ids=frozenset({"*"}),
            )
            assert client.get("/v1/sites").json() == []

            created_b = client.post("/v1/sites", json={
                "name": "Tenant B CI Site",
                "timezone": "America/Lima",
                "profile": "NG-DEMO-165",
            })
            assert created_b.status_code == 201, created_b.text
            site_b = created_b.json()
            assert len(client.get("/v1/sites").json()) == 1

        engine = get_engine()

        # Without a tenant GUC, a runtime connection sees no tenant-owned rows.
        with engine.connect() as connection:
            assert connection.execute(text("SELECT current_user")).scalar_one() == "nomoyra_app"
            assert connection.execute(text("SELECT count(*) FROM sites")).scalar_one() == 0

        # The transaction-local GUC exposes only the selected tenant's rows.
        with engine.begin() as connection:
            connection.execute(
                text("SELECT set_config('nomoyra.tenant_id', :tenant_id, true)"),
                {"tenant_id": str(tenant_a)},
            )
            visible = connection.execute(text("SELECT site_id::text FROM sites")).scalars().all()
            assert visible == [site_a["site_id"]]

        # Verify the API dependency also scopes sessions, including a transaction after commit.
        principal_state["value"] = Principal(
            subject="ci-operator-a",
            tenant_id=tenant_a,
            roles=frozenset({"tenant_admin"}),
            site_ids=frozenset({"*"}),
        )
        with TestClient(app) as client:
            assert len(client.get("/v1/sites").json()) == 1

        # RLS WITH CHECK accepts tenant A, but the composite FK rejects tenant B's site.
        with pytest.raises(DBAPIError):
            with engine.begin() as connection:
                connection.execute(
                    text("SELECT set_config('nomoyra.tenant_id', :tenant_id, true)"),
                    {"tenant_id": str(tenant_a)},
                )
                connection.execute(text("""
                    INSERT INTO assets (
                        asset_id, tenant_id, site_id, asset_type, name, lifecycle_state,
                        attributes, tags, created_at, updated_at
                    ) VALUES (
                        :asset_id, :tenant_id, :site_id, 'PV_ARRAY', 'cross-tenant-probe',
                        'PLANNED', '{}'::json, '[]'::json, now(), now()
                    )
                """), {
                    "asset_id": str(uuid4()),
                    "tenant_id": str(tenant_a),
                    "site_id": site_b["site_id"],
                })

        # Runtime access is DML only; it cannot mutate the schema.
        with pytest.raises(DBAPIError):
            with engine.begin() as connection:
                connection.execute(text("CREATE TABLE public.nomoyra_app_ddl_probe (id integer)"))
    finally:
        app.dependency_overrides.clear()
        clear_engine_caches()
