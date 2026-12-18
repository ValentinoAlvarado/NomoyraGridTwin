from datetime import datetime, timezone
from uuid import UUID, uuid4
from typing import Any

from sqlalchemy import DateTime, Float, ForeignKeyConstraint, Index, JSON, String, UniqueConstraint, Uuid
from sqlalchemy.orm import Mapped, mapped_column

from app.core import Base


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


class Site(Base):
    __tablename__ = "sites"
    __table_args__ = (
        UniqueConstraint("tenant_id", "name", name="uq_sites_tenant_name"),
        UniqueConstraint("tenant_id", "site_id", name="uq_sites_tenant_site"),
    )
    site_id: Mapped[UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid4)
    tenant_id: Mapped[UUID] = mapped_column(Uuid(as_uuid=True), nullable=False, index=True)
    name: Mapped[str] = mapped_column(String(160), nullable=False)
    timezone: Mapped[str] = mapped_column(String(64), nullable=False)
    profile: Mapped[str] = mapped_column(String(32), nullable=False)
    lifecycle_state: Mapped[str] = mapped_column(String(24), nullable=False, default="PLANNED")
    configuration_version: Mapped[str | None] = mapped_column(String(64))
    attributes: Mapped[dict] = mapped_column(JSON, nullable=False, default=dict)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=utc_now)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=utc_now, onupdate=utc_now)


class Asset(Base):
    __tablename__ = "assets"
    __table_args__ = (
        UniqueConstraint("tenant_id", "site_id", "asset_id", name="uq_assets_tenant_site_asset"),
        ForeignKeyConstraint(["tenant_id", "site_id"], ["sites.tenant_id", "sites.site_id"], name="fk_assets_site_tenant", ondelete="RESTRICT"),
        ForeignKeyConstraint(["tenant_id", "site_id", "parent_asset_id"], ["assets.tenant_id", "assets.site_id", "assets.asset_id"], name="fk_assets_parent_scope", ondelete="RESTRICT"),
        Index("ix_assets_tenant_site", "tenant_id", "site_id"),
    )
    asset_id: Mapped[UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid4)
    tenant_id: Mapped[UUID] = mapped_column(Uuid(as_uuid=True), nullable=False, index=True)
    site_id: Mapped[UUID] = mapped_column(Uuid(as_uuid=True), nullable=False)
    parent_asset_id: Mapped[UUID | None] = mapped_column(Uuid(as_uuid=True), nullable=True)
    asset_type: Mapped[str] = mapped_column(String(40), nullable=False)
    name: Mapped[str] = mapped_column(String(160), nullable=False)
    description: Mapped[str | None] = mapped_column(String(2000))
    lifecycle_state: Mapped[str] = mapped_column(String(24), nullable=False, default="PLANNED")
    manufacturer: Mapped[str | None] = mapped_column(String(160))
    model: Mapped[str | None] = mapped_column(String(160))
    serial_number_ref: Mapped[str | None] = mapped_column(String(256))
    location: Mapped[dict | None] = mapped_column(JSON)
    attributes: Mapped[dict] = mapped_column(JSON, nullable=False, default=dict)
    tags: Mapped[list[str]] = mapped_column(JSON, nullable=False, default=list)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=utc_now)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=utc_now, onupdate=utc_now)


class Device(Base):
    __tablename__ = "devices"
    __table_args__ = (
        UniqueConstraint("tenant_id", "site_id", "device_id", name="uq_devices_tenant_site_device"),
        ForeignKeyConstraint(["tenant_id", "site_id"], ["sites.tenant_id", "sites.site_id"], name="fk_devices_site_tenant", ondelete="RESTRICT"),
        ForeignKeyConstraint(["tenant_id", "site_id", "asset_id"], ["assets.tenant_id", "assets.site_id", "assets.asset_id"], name="fk_devices_asset_scope", ondelete="RESTRICT"),
        Index("ix_devices_tenant_site", "tenant_id", "site_id"),
    )
    device_id: Mapped[UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid4)
    tenant_id: Mapped[UUID] = mapped_column(Uuid(as_uuid=True), nullable=False, index=True)
    site_id: Mapped[UUID] = mapped_column(Uuid(as_uuid=True), nullable=False)
    asset_id: Mapped[UUID | None] = mapped_column(Uuid(as_uuid=True), nullable=True)
    device_type: Mapped[str] = mapped_column(String(40), nullable=False)
    protocol: Mapped[str] = mapped_column(String(24), nullable=False)
    manufacturer: Mapped[str | None] = mapped_column(String(160))
    model: Mapped[str | None] = mapped_column(String(160))
    firmware_version: Mapped[str | None] = mapped_column(String(128))
    register_map_version: Mapped[str | None] = mapped_column(String(128))
    connection_profile_ref: Mapped[str | None] = mapped_column(String(512))
    credential_ref: Mapped[str | None] = mapped_column(String(512))
    communication_state: Mapped[str] = mapped_column(String(24), nullable=False, default="UNKNOWN")
    last_seen_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=utc_now)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=utc_now, onupdate=utc_now)


class Signal(Base):
    __tablename__ = "signals"
    __table_args__ = (
        UniqueConstraint("tenant_id", "site_id", "signal_id", name="uq_signals_tenant_site_signal"),
        UniqueConstraint("tenant_id", "asset_id", "semantic_name", name="uq_signals_asset_semantic"),
        ForeignKeyConstraint(["tenant_id", "site_id"], ["sites.tenant_id", "sites.site_id"], name="fk_signals_site_tenant", ondelete="RESTRICT"),
        ForeignKeyConstraint(["tenant_id", "site_id", "asset_id"], ["assets.tenant_id", "assets.site_id", "assets.asset_id"], name="fk_signals_asset_scope", ondelete="RESTRICT"),
        Index("ix_signals_tenant_site", "tenant_id", "site_id"),
    )
    signal_id: Mapped[UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid4)
    tenant_id: Mapped[UUID] = mapped_column(Uuid(as_uuid=True), nullable=False, index=True)
    site_id: Mapped[UUID] = mapped_column(Uuid(as_uuid=True), nullable=False)
    asset_id: Mapped[UUID] = mapped_column(Uuid(as_uuid=True), nullable=False)
    semantic_name: Mapped[str] = mapped_column(String(128), nullable=False)
    display_name: Mapped[str | None] = mapped_column(String(160))
    description: Mapped[str | None] = mapped_column(String(2000))
    quantity_kind: Mapped[str] = mapped_column(String(32), nullable=False)
    unit: Mapped[str] = mapped_column(String(32), nullable=False)
    value_type: Mapped[str] = mapped_column(String(16), nullable=False)
    direction: Mapped[str] = mapped_column(String(32), nullable=False)
    ac_dc: Mapped[str | None] = mapped_column(String(16))
    phase: Mapped[str | None] = mapped_column(String(24))
    valid_range: Mapped[dict | None] = mapped_column(JSON)
    expected_period_ms: Mapped[int | None] = mapped_column()
    provenance_policy: Mapped[list[str]] = mapped_column(JSON, nullable=False)
    source_protocols: Mapped[list[str]] = mapped_column(JSON, nullable=False, default=list)
    calibration_required: Mapped[bool] = mapped_column(nullable=False, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=utc_now)



class MeasurementEvent(Base):
    __tablename__ = "measurement_events"
    __table_args__ = (
        ForeignKeyConstraint(["tenant_id", "site_id"], ["sites.tenant_id", "sites.site_id"], name="fk_measurements_site_tenant", ondelete="RESTRICT"),
        ForeignKeyConstraint(["tenant_id", "site_id", "asset_id"], ["assets.tenant_id", "assets.site_id", "assets.asset_id"], name="fk_measurements_asset_scope", ondelete="RESTRICT"),
        ForeignKeyConstraint(["tenant_id", "site_id", "device_id"], ["devices.tenant_id", "devices.site_id", "devices.device_id"], name="fk_measurements_device_scope", ondelete="RESTRICT"),
        ForeignKeyConstraint(["tenant_id", "site_id", "signal_id"], ["signals.tenant_id", "signals.site_id", "signals.signal_id"], name="fk_measurements_signal_scope", ondelete="RESTRICT"),
        Index("ix_measurements_tenant_site_acquired", "tenant_id", "site_id", "timestamp_acquired"),
        Index("ix_measurements_asset_acquired", "asset_id", "timestamp_acquired"),
        Index("ix_measurements_signal_acquired", "signal_id", "timestamp_acquired"),
    )

    event_id: Mapped[UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True)
    tenant_id: Mapped[UUID] = mapped_column(Uuid(as_uuid=True), nullable=False, index=True)
    site_id: Mapped[UUID] = mapped_column(Uuid(as_uuid=True), nullable=False)
    asset_id: Mapped[UUID] = mapped_column(Uuid(as_uuid=True), nullable=False)
    device_id: Mapped[UUID | None] = mapped_column(Uuid(as_uuid=True), nullable=True)
    signal_id: Mapped[UUID] = mapped_column(Uuid(as_uuid=True), nullable=False)
    timestamp_device: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    timestamp_acquired: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    timestamp_received: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=utc_now)
    sequence_number: Mapped[int | None] = mapped_column()
    source_protocol: Mapped[str] = mapped_column(String(24), nullable=False)
    register_map_version: Mapped[str | None] = mapped_column(String(128))
    value: Mapped[Any] = mapped_column(JSON, nullable=False)
    value_raw: Mapped[Any | None] = mapped_column(JSON)
    raw_scale: Mapped[float | None] = mapped_column(Float)
    unit: Mapped[str] = mapped_column(String(32), nullable=False)
    quality: Mapped[str] = mapped_column(String(24), nullable=False)
    provenance: Mapped[str] = mapped_column(String(24), nullable=False)
    uncertainty: Mapped[dict[str, Any] | None] = mapped_column(JSON)
    calibration_ref: Mapped[str | None] = mapped_column(String(512))
    source_timestamp_offset_ms: Mapped[float | None] = mapped_column(Float)
    correlation_id: Mapped[str | None] = mapped_column(String(128))
