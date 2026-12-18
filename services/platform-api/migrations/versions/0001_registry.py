"""Initial site, asset, device and signal registries."""

from alembic import op
import sqlalchemy as sa


revision = "0001_registry"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "sites",
        sa.Column("site_id", sa.Uuid(as_uuid=True), primary_key=True),
        sa.Column("tenant_id", sa.Uuid(as_uuid=True), nullable=False),
        sa.Column("name", sa.String(160), nullable=False),
        sa.Column("timezone", sa.String(64), nullable=False),
        sa.Column("profile", sa.String(32), nullable=False),
        sa.Column("lifecycle_state", sa.String(24), nullable=False),
        sa.Column("configuration_version", sa.String(64), nullable=True),
        sa.Column("attributes", sa.JSON(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.UniqueConstraint("tenant_id", "name", name="uq_sites_tenant_name"),
        sa.UniqueConstraint("tenant_id", "site_id", name="uq_sites_tenant_site"),
    )
    op.create_index("ix_sites_tenant_id", "sites", ["tenant_id"])

    op.create_table(
        "assets",
        sa.Column("asset_id", sa.Uuid(as_uuid=True), primary_key=True),
        sa.Column("tenant_id", sa.Uuid(as_uuid=True), nullable=False),
        sa.Column("site_id", sa.Uuid(as_uuid=True), sa.ForeignKey("sites.site_id", ondelete="RESTRICT"), nullable=False),
        sa.Column("parent_asset_id", sa.Uuid(as_uuid=True), sa.ForeignKey("assets.asset_id", ondelete="RESTRICT"), nullable=True),
        sa.Column("asset_type", sa.String(40), nullable=False),
        sa.Column("name", sa.String(160), nullable=False),
        sa.Column("description", sa.String(2000), nullable=True),
        sa.Column("lifecycle_state", sa.String(24), nullable=False),
        sa.Column("manufacturer", sa.String(160), nullable=True),
        sa.Column("model", sa.String(160), nullable=True),
        sa.Column("serial_number_ref", sa.String(256), nullable=True),
        sa.Column("location", sa.JSON(), nullable=True),
        sa.Column("attributes", sa.JSON(), nullable=False),
        sa.Column("tags", sa.JSON(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_assets_tenant_id", "assets", ["tenant_id"])
    op.create_index("ix_assets_tenant_site", "assets", ["tenant_id", "site_id"])

    op.create_table(
        "devices",
        sa.Column("device_id", sa.Uuid(as_uuid=True), primary_key=True),
        sa.Column("tenant_id", sa.Uuid(as_uuid=True), nullable=False),
        sa.Column("site_id", sa.Uuid(as_uuid=True), sa.ForeignKey("sites.site_id", ondelete="RESTRICT"), nullable=False),
        sa.Column("asset_id", sa.Uuid(as_uuid=True), sa.ForeignKey("assets.asset_id", ondelete="RESTRICT"), nullable=True),
        sa.Column("device_type", sa.String(40), nullable=False),
        sa.Column("protocol", sa.String(24), nullable=False),
        sa.Column("manufacturer", sa.String(160), nullable=True),
        sa.Column("model", sa.String(160), nullable=True),
        sa.Column("firmware_version", sa.String(128), nullable=True),
        sa.Column("register_map_version", sa.String(128), nullable=True),
        sa.Column("connection_profile_ref", sa.String(512), nullable=True),
        sa.Column("credential_ref", sa.String(512), nullable=True),
        sa.Column("communication_state", sa.String(24), nullable=False),
        sa.Column("last_seen_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_devices_tenant_id", "devices", ["tenant_id"])
    op.create_index("ix_devices_tenant_site", "devices", ["tenant_id", "site_id"])

    op.create_table(
        "signals",
        sa.Column("signal_id", sa.Uuid(as_uuid=True), primary_key=True),
        sa.Column("tenant_id", sa.Uuid(as_uuid=True), nullable=False),
        sa.Column("site_id", sa.Uuid(as_uuid=True), sa.ForeignKey("sites.site_id", ondelete="RESTRICT"), nullable=False),
        sa.Column("asset_id", sa.Uuid(as_uuid=True), sa.ForeignKey("assets.asset_id", ondelete="RESTRICT"), nullable=False),
        sa.Column("semantic_name", sa.String(128), nullable=False),
        sa.Column("display_name", sa.String(160), nullable=True),
        sa.Column("description", sa.String(2000), nullable=True),
        sa.Column("quantity_kind", sa.String(32), nullable=False),
        sa.Column("unit", sa.String(32), nullable=False),
        sa.Column("value_type", sa.String(16), nullable=False),
        sa.Column("direction", sa.String(32), nullable=False),
        sa.Column("ac_dc", sa.String(16), nullable=True),
        sa.Column("phase", sa.String(24), nullable=True),
        sa.Column("valid_range", sa.JSON(), nullable=True),
        sa.Column("expected_period_ms", sa.Integer(), nullable=True),
        sa.Column("provenance_policy", sa.JSON(), nullable=False),
        sa.Column("source_protocols", sa.JSON(), nullable=False),
        sa.Column("calibration_required", sa.Boolean(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.UniqueConstraint("tenant_id", "asset_id", "semantic_name", name="uq_signals_asset_semantic"),
    )
    op.create_index("ix_signals_tenant_id", "signals", ["tenant_id"])
    op.create_index("ix_signals_tenant_site", "signals", ["tenant_id", "site_id"])


def downgrade() -> None:
    op.drop_table("signals")
    op.drop_table("devices")
    op.drop_table("assets")
    op.drop_table("sites")
