"""Enforce tenant/site referential integrity and PostgreSQL row-level security."""

from alembic import op


revision = "0003_tenant_integrity_rls"
down_revision = "0002_measurements"
branch_labels = None
depends_on = None


TABLES = ("sites", "assets", "devices", "signals", "measurement_events")


def upgrade() -> None:
    if op.get_bind().dialect.name != "postgresql":
        return

    # Replace legacy single-column relationships with tenant/site-scoped FKs.
    for table, constraints in (
        ("assets", ("assets_site_id_fkey", "assets_parent_asset_id_fkey")),
        ("devices", ("devices_site_id_fkey", "devices_asset_id_fkey")),
        ("signals", ("signals_site_id_fkey", "signals_asset_id_fkey")),
        ("measurement_events", (
            "measurement_events_site_id_fkey",
            "measurement_events_asset_id_fkey",
            "measurement_events_device_id_fkey",
            "measurement_events_signal_id_fkey",
        )),
    ):
        for constraint in constraints:
            op.drop_constraint(constraint, table, type_="foreignkey")

    op.create_unique_constraint("uq_assets_tenant_site_asset", "assets", ["tenant_id", "site_id", "asset_id"])
    op.create_unique_constraint("uq_devices_tenant_site_device", "devices", ["tenant_id", "site_id", "device_id"])
    op.create_unique_constraint("uq_signals_tenant_site_signal", "signals", ["tenant_id", "site_id", "signal_id"])

    op.create_foreign_key(
        "fk_assets_site_tenant", "assets", "sites",
        ["tenant_id", "site_id"], ["tenant_id", "site_id"], ondelete="RESTRICT"
    )
    op.create_foreign_key(
        "fk_assets_parent_scope", "assets", "assets",
        ["tenant_id", "site_id", "parent_asset_id"],
        ["tenant_id", "site_id", "asset_id"], ondelete="RESTRICT"
    )
    op.create_foreign_key(
        "fk_devices_site_tenant", "devices", "sites",
        ["tenant_id", "site_id"], ["tenant_id", "site_id"], ondelete="RESTRICT"
    )
    op.create_foreign_key(
        "fk_devices_asset_scope", "devices", "assets",
        ["tenant_id", "site_id", "asset_id"],
        ["tenant_id", "site_id", "asset_id"], ondelete="RESTRICT"
    )
    op.create_foreign_key(
        "fk_signals_site_tenant", "signals", "sites",
        ["tenant_id", "site_id"], ["tenant_id", "site_id"], ondelete="RESTRICT"
    )
    op.create_foreign_key(
        "fk_signals_asset_scope", "signals", "assets",
        ["tenant_id", "site_id", "asset_id"],
        ["tenant_id", "site_id", "asset_id"], ondelete="RESTRICT"
    )
    op.create_foreign_key(
        "fk_measurements_site_tenant", "measurement_events", "sites",
        ["tenant_id", "site_id"], ["tenant_id", "site_id"], ondelete="RESTRICT"
    )
    op.create_foreign_key(
        "fk_measurements_asset_scope", "measurement_events", "assets",
        ["tenant_id", "site_id", "asset_id"],
        ["tenant_id", "site_id", "asset_id"], ondelete="RESTRICT"
    )
    op.create_foreign_key(
        "fk_measurements_device_scope", "measurement_events", "devices",
        ["tenant_id", "site_id", "device_id"],
        ["tenant_id", "site_id", "device_id"], ondelete="RESTRICT"
    )
    op.create_foreign_key(
        "fk_measurements_signal_scope", "measurement_events", "signals",
        ["tenant_id", "site_id", "signal_id"],
        ["tenant_id", "site_id", "signal_id"], ondelete="RESTRICT"
    )

    # The application role is neither an owner nor a BYPASSRLS role.
    # app/core.py sets this transaction-local GUC from the verified JWT tenant.
    for table in TABLES:
        op.execute(f"ALTER TABLE {table} ENABLE ROW LEVEL SECURITY")
        op.execute(
            f"""
            CREATE POLICY tenant_isolation_{table}
            ON {table}
            FOR ALL
            USING (
                tenant_id = NULLIF(current_setting('nomoyra.tenant_id', true), '')::uuid
            )
            WITH CHECK (
                tenant_id = NULLIF(current_setting('nomoyra.tenant_id', true), '')::uuid
            )
            """
        )


def downgrade() -> None:
    if op.get_bind().dialect.name != "postgresql":
        return

    for table in TABLES:
        op.execute(f"DROP POLICY tenant_isolation_{table} ON {table}")
        op.execute(f"ALTER TABLE {table} DISABLE ROW LEVEL SECURITY")

    for table, constraints in (
        ("measurement_events", (
            "fk_measurements_signal_scope",
            "fk_measurements_device_scope",
            "fk_measurements_asset_scope",
            "fk_measurements_site_tenant",
        )),
        ("signals", ("fk_signals_asset_scope", "fk_signals_site_tenant")),
        ("devices", ("fk_devices_asset_scope", "fk_devices_site_tenant")),
        ("assets", ("fk_assets_parent_scope", "fk_assets_site_tenant")),
    ):
        for constraint in constraints:
            op.drop_constraint(constraint, table, type_="foreignkey")

    op.drop_constraint("uq_signals_tenant_site_signal", "signals", type_="unique")
    op.drop_constraint("uq_devices_tenant_site_device", "devices", type_="unique")
    op.drop_constraint("uq_assets_tenant_site_asset", "assets", type_="unique")

    op.create_foreign_key("assets_site_id_fkey", "assets", "sites", ["site_id"], ["site_id"], ondelete="RESTRICT")
    op.create_foreign_key(
        "assets_parent_asset_id_fkey", "assets", "assets",
        ["parent_asset_id"], ["asset_id"], ondelete="RESTRICT"
    )
    op.create_foreign_key("devices_site_id_fkey", "devices", "sites", ["site_id"], ["site_id"], ondelete="RESTRICT")
    op.create_foreign_key("devices_asset_id_fkey", "devices", "assets", ["asset_id"], ["asset_id"], ondelete="RESTRICT")
    op.create_foreign_key("signals_site_id_fkey", "signals", "sites", ["site_id"], ["site_id"], ondelete="RESTRICT")
    op.create_foreign_key("signals_asset_id_fkey", "signals", "assets", ["asset_id"], ["asset_id"], ondelete="RESTRICT")
    op.create_foreign_key(
        "measurement_events_site_id_fkey", "measurement_events", "sites",
        ["site_id"], ["site_id"], ondelete="RESTRICT"
    )
    op.create_foreign_key(
        "measurement_events_asset_id_fkey", "measurement_events", "assets",
        ["asset_id"], ["asset_id"], ondelete="RESTRICT"
    )
    op.create_foreign_key(
        "measurement_events_device_id_fkey", "measurement_events", "devices",
        ["device_id"], ["device_id"], ondelete="RESTRICT"
    )
    op.create_foreign_key(
        "measurement_events_signal_id_fkey", "measurement_events", "signals",
        ["signal_id"], ["signal_id"], ondelete="RESTRICT"
    )
