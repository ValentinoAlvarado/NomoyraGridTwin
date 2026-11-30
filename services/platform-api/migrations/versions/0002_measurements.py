"""Persist normalized measurement events."""

from alembic import op
import sqlalchemy as sa


revision = "0002_measurements"
down_revision = "0001_registry"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "measurement_events",
        sa.Column("event_id", sa.Uuid(as_uuid=True), primary_key=True),
        sa.Column("tenant_id", sa.Uuid(as_uuid=True), nullable=False),
        sa.Column("site_id", sa.Uuid(as_uuid=True), sa.ForeignKey("sites.site_id", ondelete="RESTRICT"), nullable=False),
        sa.Column("asset_id", sa.Uuid(as_uuid=True), sa.ForeignKey("assets.asset_id", ondelete="RESTRICT"), nullable=False),
        sa.Column("device_id", sa.Uuid(as_uuid=True), sa.ForeignKey("devices.device_id", ondelete="RESTRICT"), nullable=True),
        sa.Column("signal_id", sa.Uuid(as_uuid=True), sa.ForeignKey("signals.signal_id", ondelete="RESTRICT"), nullable=False),
        sa.Column("timestamp_device", sa.DateTime(timezone=True), nullable=True),
        sa.Column("timestamp_acquired", sa.DateTime(timezone=True), nullable=False),
        sa.Column("timestamp_received", sa.DateTime(timezone=True), nullable=False),
        sa.Column("sequence_number", sa.BigInteger(), nullable=True),
        sa.Column("source_protocol", sa.String(24), nullable=False),
        sa.Column("register_map_version", sa.String(128), nullable=True),
        sa.Column("value", sa.JSON(), nullable=False),
        sa.Column("value_raw", sa.JSON(), nullable=True),
        sa.Column("raw_scale", sa.Float(), nullable=True),
        sa.Column("unit", sa.String(32), nullable=False),
        sa.Column("quality", sa.String(24), nullable=False),
        sa.Column("provenance", sa.String(24), nullable=False),
        sa.Column("uncertainty", sa.JSON(), nullable=True),
        sa.Column("calibration_ref", sa.String(512), nullable=True),
        sa.Column("source_timestamp_offset_ms", sa.Float(), nullable=True),
        sa.Column("correlation_id", sa.String(128), nullable=True),
    )
    op.create_index("ix_measurement_events_tenant_id", "measurement_events", ["tenant_id"])
    op.create_index(
        "ix_measurements_tenant_site_acquired",
        "measurement_events",
        ["tenant_id", "site_id", "timestamp_acquired"],
    )
    op.create_index(
        "ix_measurements_asset_acquired",
        "measurement_events",
        ["asset_id", "timestamp_acquired"],
    )
    op.create_index(
        "ix_measurements_signal_acquired",
        "measurement_events",
        ["signal_id", "timestamp_acquired"],
    )


def downgrade() -> None:
    op.drop_table("measurement_events")
