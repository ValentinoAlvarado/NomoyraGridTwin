"""Run a non-destructive PostgreSQL smoke check using the API runtime credentials.

Run from the repository root with services/platform-api on PYTHONPATH:
    python services/platform-api/scripts/verify_local_postgres.py

The tenant-isolation probe inserts one synthetic site inside a transaction and
rolls the transaction back. It never persists test data.
"""
from __future__ import annotations

import sys
from uuid import uuid4

from sqlalchemy import create_engine, text
from sqlalchemy.exc import DBAPIError

from app.core import get_settings


EXPECTED_DATABASE = "nomoyra_grid_twin_dev"
EXPECTED_ROLE = "nomoyra_app"
PROTECTED_TABLES = {
    "sites",
    "assets",
    "devices",
    "signals",
    "measurement_events",
}


def require(condition: bool, message: str) -> None:
    if not condition:
        raise RuntimeError(message)


def main() -> int:
    settings = get_settings()
    engine = create_engine(settings.database_url, pool_pre_ping=True)
    try:
        with engine.connect() as connection:
            identity = connection.execute(
                text("SELECT session_user, current_user, current_database()")
            ).one()
            require(
                identity.session_user == EXPECTED_ROLE
                and identity.current_user == EXPECTED_ROLE,
                f"Runtime connection must use {EXPECTED_ROLE}; got "
                f"session_user={identity.session_user}, current_user={identity.current_user}",
            )
            require(
                identity.current_database == EXPECTED_DATABASE,
                f"Refusing to inspect unexpected database: {identity.current_database}",
            )

            privileges = connection.execute(
                text(
                    """
                    SELECT
                        rolsuper,
                        rolcreatedb,
                        rolcreaterole,
                        rolbypassrls,
                        has_schema_privilege(current_user, 'public', 'CREATE') AS schema_create,
                        EXISTS (
                            SELECT 1 FROM pg_class AS cls
                            JOIN pg_namespace AS ns ON ns.oid = cls.relnamespace
                            WHERE ns.nspname = 'public'
                              AND cls.relkind IN ('r', 'p')
                              AND cls.relowner = current_user::regrole::oid
                        ) AS owns_public_table,
                        EXISTS (
                            SELECT 1 FROM pg_namespace AS ns
                            WHERE ns.nspname = 'public' AND ns.nspowner = current_user::regrole::oid
                        ) AS owns_public_schema,
                        has_table_privilege(current_user, 'public.sites', 'SELECT') AS can_select,
                        has_table_privilege(current_user, 'public.sites', 'INSERT') AS can_insert,
                        has_table_privilege(current_user, 'public.sites', 'UPDATE') AS can_update,
                        has_table_privilege(current_user, 'public.sites', 'DELETE') AS can_delete
                    FROM pg_roles
                    WHERE rolname = current_user
                    """
                )
            ).one()
            require(
                not any(
                    (
                        privileges.rolsuper,
                        privileges.rolcreatedb,
                        privileges.rolcreaterole,
                        privileges.rolbypassrls,
                        privileges.schema_create,
                        privileges.owns_public_table,
                        privileges.owns_public_schema,
                        privileges.can_delete,
                    )
                ),
                f"Runtime role has an excessive privilege: {privileges}",
            )
            require(
                privileges.can_select and privileges.can_insert and privileges.can_update,
                "Runtime role is missing expected SELECT/INSERT/UPDATE privileges.",
            )

            tables = set(
                connection.execute(
                    text(
                        """
                        SELECT tablename
                        FROM pg_tables
                        WHERE schemaname = 'public' AND rowsecurity
                        """
                    )
                ).scalars()
            )
            require(
                PROTECTED_TABLES.issubset(tables),
                f"RLS is not enabled on all protected tables; found {sorted(tables)}",
            )

            policies = set(
                connection.execute(
                    text(
                        """
                        SELECT tablename
                        FROM pg_policies
                        WHERE schemaname = 'public'
                          AND policyname = 'tenant_isolation_' || tablename
                          AND cmd = 'ALL'
                        """
                    )
                ).scalars()
            )
            require(
                PROTECTED_TABLES.issubset(policies),
                f"Tenant policies missing or incomplete; found {sorted(policies)}",
            )

        # Verify RLS visibility and INSERT under the runtime role using a
        # transaction-local tenant context. The synthetic row is rolled back.
        tenant_a, tenant_b = uuid4(), uuid4()
        with engine.connect() as connection:
            transaction = connection.begin()
            try:
                connection.execute(
                    text("SELECT set_config('nomoyra.tenant_id', :tenant, true)"),
                    {"tenant": str(tenant_a)},
                )
                connection.execute(
                    text(
                        """
                        INSERT INTO public.sites
                            (site_id, tenant_id, name, timezone, profile,
                             lifecycle_state, attributes, created_at, updated_at)
                        VALUES
                            (:site_id, :tenant_id, :name, 'America/Lima',
                             'NG-DEMO-165', 'PLANNED', '{}'::json, now(), now())
                        """
                    ),
                    {
                        "site_id": str(uuid4()),
                        "tenant_id": str(tenant_a),
                        "name": f"__local_rls_probe_{uuid4().hex[:12]}",
                    },
                )
                visible_a = connection.execute(
                    text("SELECT count(*) FROM public.sites WHERE tenant_id = :tenant"),
                    {"tenant": str(tenant_a)},
                ).scalar_one()
                require(visible_a == 1, "Tenant A cannot read its own inserted probe row.")

                connection.execute(
                    text("SELECT set_config('nomoyra.tenant_id', :tenant, true)"),
                    {"tenant": str(tenant_b)},
                )
                visible_b = connection.execute(
                    text("SELECT count(*) FROM public.sites WHERE tenant_id = :tenant"),
                    {"tenant": str(tenant_a)},
                ).scalar_one()
                require(visible_b == 0, "Tenant B can see Tenant A's row; RLS isolation failed.")

                connection.execute(
                    text("SELECT set_config('nomoyra.tenant_id', '', true)")
                )
                visible_without_context = connection.execute(
                    text("SELECT count(*) FROM public.sites")
                ).scalar_one()
                require(
                    visible_without_context == 0,
                    "Rows are visible without tenant context; RLS fail-closed check failed.",
                )
            finally:
                transaction.rollback()

        # DDL denial is tested in a separate rolled-back transaction.
        with engine.connect() as connection:
            transaction = connection.begin()
            try:
                try:
                    connection.execute(
                        text("CREATE TABLE public.__nomoyra_runtime_ddl_probe (id integer)")
                    )
                except DBAPIError:
                    transaction.rollback()
                else:
                    transaction.rollback()
                    raise RuntimeError("Runtime role unexpectedly created a table.")
            finally:
                if transaction.is_active:
                    transaction.rollback()

        print("PASS: runtime role identity and database target")
        print("PASS: runtime role is non-superuser, non-owner style, no BYPASSRLS/DDL/DELETE")
        print("PASS: SELECT/INSERT/UPDATE runtime grants")
        print("PASS: RLS enabled and tenant policies present on all five protected tables")
        print("PASS: Tenant A sees its row; Tenant B and missing context see zero rows")
        print("PASS: runtime DDL denied")
        print("PASS: synthetic RLS probe rolled back; no test row persisted")
        return 0
    finally:
        engine.dispose()


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        raise SystemExit(1)
