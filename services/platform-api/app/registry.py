from datetime import datetime, timezone
import math
from typing import Any, Literal
from uuid import UUID, uuid4
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from pydantic import BaseModel, ConfigDict, Field, field_validator
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core import Principal, assert_site_access, get_tenant_db, require_roles, validate_contract
from app.models import Asset, Device, MeasurementEvent, Signal, Site


router = APIRouter()


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


def checked(model: BaseModel, definition: str):
    validate_contract(definition, model.model_dump(mode="json", exclude_none=True))
    return model


def commit_or_conflict(session: Session) -> None:
    try:
        session.commit()
    except IntegrityError as exc:
        session.rollback()
        raise HTTPException(status_code=409, detail="Registry uniqueness or reference constraint conflict") from exc


def require_site(session: Session, principal: Principal, site_id: UUID) -> Site:
    assert_site_access(principal, site_id)
    site = session.scalar(select(Site).where(
        Site.site_id == site_id, Site.tenant_id == principal.tenant_id
    ))
    if site is None:
        raise HTTPException(status_code=404, detail="Site not found")
    return site


class ReadModel(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    @field_validator("created_at", "updated_at", mode="before", check_fields=False)
    @classmethod
    def normalize_utc(cls, value):
        if isinstance(value, datetime) and value.tzinfo is None:
            return value.replace(tzinfo=timezone.utc)
        return value


class SiteCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    name: str = Field(min_length=1, max_length=160)
    timezone: str = Field(min_length=1, max_length=64)
    profile: Literal["NG-DEMO-165", "NG-OFFGRID-REF", "NG-GRID-CONNECTED-REF"]
    configuration_version: str | None = Field(default=None, max_length=64)
    attributes: dict[str, Any] = Field(default_factory=dict)

    @field_validator("timezone")
    @classmethod
    def validate_timezone(cls, value: str) -> str:
        try:
            ZoneInfo(value)
        except ZoneInfoNotFoundError as exc:
            raise ValueError("timezone must be a valid IANA timezone") from exc
        return value


class SiteRead(ReadModel):
    schema_version: Literal["1.0"] = "1.0"
    site_id: UUID
    tenant_id: UUID
    name: str
    timezone: str
    profile: str
    lifecycle_state: str
    configuration_version: str | None
    attributes: dict[str, Any]
    created_at: datetime
    updated_at: datetime


class AssetCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    site_id: UUID
    parent_asset_id: UUID | None = None
    asset_type: Literal["PV_MODULE", "PV_STRING", "PV_ARRAY", "MPPT", "INVERTER", "PCS", "BATTERY", "BESS", "BMS", "LOAD", "FEEDER", "METER", "TRANSDUCER", "MEASUREMENT_CHANNEL", "GATEWAY", "CONTROLLER", "PROTECTION", "SYSTEM_ENERGY"]
    name: str = Field(min_length=1, max_length=160)
    description: str | None = Field(default=None, max_length=2000)
    manufacturer: str | None = Field(default=None, max_length=160)
    model: str | None = Field(default=None, max_length=160)
    serial_number_ref: str | None = Field(default=None, max_length=256)
    location: dict[str, Any] | None = None
    attributes: dict[str, Any] = Field(default_factory=dict)
    tags: list[str] = Field(default_factory=list)


class AssetRead(ReadModel):
    schema_version: Literal["1.0"] = "1.0"
    asset_id: UUID
    tenant_id: UUID
    site_id: UUID
    parent_asset_id: UUID | None
    asset_type: str
    name: str
    description: str | None
    lifecycle_state: str
    manufacturer: str | None
    model: str | None
    serial_number_ref: str | None
    location: dict[str, Any] | None
    attributes: dict[str, Any]
    tags: list[str]
    created_at: datetime
    updated_at: datetime


class DeviceCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    site_id: UUID
    asset_id: UUID | None = None
    device_type: Literal["BMS", "PCS_CONTROLLER", "INVERTER_CONTROLLER", "MPPT_CONTROLLER", "POWER_METER", "ENERGY_METER", "DAQ", "GATEWAY", "ENVIRONMENT_SENSOR", "OTHER"]
    protocol: Literal["MODBUS_RTU", "MODBUS_TCP", "CAN", "OPC_UA", "ANALOG", "DIGITAL", "OEM_API", "MQTT", "SIMULATION", "SERIAL", "I2C", "ONEWIRE", "UNKNOWN"]
    manufacturer: str | None = Field(default=None, max_length=160)
    model: str | None = Field(default=None, max_length=160)
    firmware_version: str | None = Field(default=None, max_length=128)
    register_map_version: str | None = Field(default=None, max_length=128)
    connection_profile_ref: str | None = Field(default=None, max_length=512)
    credential_ref: str | None = Field(default=None, max_length=512)


class DeviceRead(ReadModel):
    schema_version: Literal["1.0"] = "1.0"
    device_id: UUID
    tenant_id: UUID
    site_id: UUID
    asset_id: UUID | None
    device_type: str
    protocol: str
    manufacturer: str | None
    model: str | None
    firmware_version: str | None
    register_map_version: str | None
    connection_profile_ref: str | None
    credential_ref: str | None
    communication_state: str
    last_seen_at: datetime | None
    created_at: datetime
    updated_at: datetime

    @field_validator("last_seen_at", mode="before")
    @classmethod
    def normalize_last_seen(cls, value):
        if isinstance(value, datetime) and value.tzinfo is None:
            return value.replace(tzinfo=timezone.utc)
        return value


class SignalCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    site_id: UUID
    asset_id: UUID
    semantic_name: str = Field(min_length=2, max_length=128, pattern=r"^[a-z][a-z0-9_.-]{1,127}$")
    display_name: str | None = Field(default=None, max_length=160)
    description: str | None = Field(default=None, max_length=2000)
    quantity_kind: Literal["VOLTAGE", "CURRENT", "ACTIVE_POWER", "REACTIVE_POWER", "APPARENT_POWER", "ENERGY", "FREQUENCY", "POWER_FACTOR", "STATE_OF_CHARGE", "STATE_OF_HEALTH", "TEMPERATURE", "RELATIVE_HUMIDITY", "IRRADIANCE", "STATUS", "COUNTER", "OTHER"]
    unit: str = Field(min_length=1, max_length=32)
    value_type: Literal["NUMBER", "INTEGER", "BOOLEAN", "STRING"]
    direction: Literal["POSITIVE_INTO_ASSET", "POSITIVE_OUT_OF_ASSET", "BIDIRECTIONAL", "NOT_APPLICABLE", "UNDEFINED"]
    ac_dc: Literal["AC", "DC", "NOT_APPLICABLE"] | None = None
    phase: Literal["L1", "L2", "L3", "L1_L2", "L2_L3", "L3_L1", "TOTAL", "DC", "NOT_APPLICABLE"] | None = None
    valid_range: dict[str, float] | None = None
    expected_period_ms: int | None = Field(default=None, gt=0)
    provenance_policy: list[Literal["MEASURED", "OEM_REPORTED", "ESTIMATED", "FORECAST", "SIMULATED", "COMMANDED"]] = Field(min_length=1)
    source_protocols: list[Literal["MODBUS_RTU", "MODBUS_TCP", "CAN", "OPC_UA", "ANALOG", "DIGITAL", "OEM_API", "MQTT", "SIMULATION", "SERIAL", "I2C", "ONEWIRE", "UNKNOWN"]] = Field(default_factory=list)
    calibration_required: bool = False


class SignalRead(ReadModel):
    schema_version: Literal["1.0"] = "1.0"
    signal_id: UUID
    tenant_id: UUID
    site_id: UUID
    asset_id: UUID
    semantic_name: str
    display_name: str | None
    description: str | None
    quantity_kind: str
    unit: str
    value_type: str
    direction: str
    ac_dc: str | None
    phase: str | None
    valid_range: dict[str, float] | None
    expected_period_ms: int | None
    provenance_policy: list[str]
    source_protocols: list[str]
    calibration_required: bool
    created_at: datetime


def read_record(model_type, entity, definition: str):
    return checked(model_type.model_validate(entity), definition)


@router.post("/sites", response_model=SiteRead, status_code=status.HTTP_201_CREATED)
def create_site(payload: SiteCreate, session: Session = Depends(get_tenant_db), principal: Principal = Depends(require_roles("tenant_admin"))):
    now = utc_now()
    entity = Site(
        site_id=uuid4(), tenant_id=principal.tenant_id, name=payload.name, timezone=payload.timezone,
        profile=payload.profile, lifecycle_state="PLANNED", configuration_version=payload.configuration_version,
        attributes=payload.attributes, created_at=now, updated_at=now,
    )
    read_record(SiteRead, entity, "Site")
    session.add(entity)
    commit_or_conflict(session)
    return read_record(SiteRead, entity, "Site")


@router.get("/sites", response_model=list[SiteRead])
def list_sites(limit: int = Query(100, ge=1, le=500), offset: int = Query(0, ge=0),
               session: Session = Depends(get_tenant_db),
               principal: Principal = Depends(require_roles("tenant_admin", "site_admin", "energy_engineer", "ot_engineer", "viewer"))):
    query = select(Site).where(Site.tenant_id == principal.tenant_id)
    if not principal.roles.intersection({"platform_admin", "tenant_admin"}) and "*" not in principal.site_ids:
        query = query.where(Site.site_id.in_([UUID(value) for value in principal.site_ids]))
    records = session.scalars(query.order_by(Site.name).limit(limit).offset(offset)).all()
    return [read_record(SiteRead, row, "Site") for row in records]


@router.post("/assets", response_model=AssetRead, status_code=status.HTTP_201_CREATED)
def create_asset(payload: AssetCreate, session: Session = Depends(get_tenant_db),
                 principal: Principal = Depends(require_roles("tenant_admin", "site_admin", "energy_engineer"))):
    require_site(session, principal, payload.site_id)
    if payload.parent_asset_id:
        parent = session.scalar(select(Asset).where(
            Asset.asset_id == payload.parent_asset_id, Asset.tenant_id == principal.tenant_id, Asset.site_id == payload.site_id
        ))
        if parent is None:
            raise HTTPException(status_code=422, detail="Parent asset must belong to the same tenant and site")
    now = utc_now()
    entity = Asset(
        asset_id=uuid4(), tenant_id=principal.tenant_id, site_id=payload.site_id,
        parent_asset_id=payload.parent_asset_id, asset_type=payload.asset_type, name=payload.name,
        description=payload.description, lifecycle_state="PLANNED", manufacturer=payload.manufacturer,
        model=payload.model, serial_number_ref=payload.serial_number_ref, location=payload.location,
        attributes=payload.attributes, tags=payload.tags, created_at=now, updated_at=now,
    )
    read_record(AssetRead, entity, "Asset")
    session.add(entity)
    commit_or_conflict(session)
    return read_record(AssetRead, entity, "Asset")


@router.get("/assets", response_model=list[AssetRead])
def list_assets(site_id: UUID | None = None, limit: int = Query(100, ge=1, le=500), offset: int = Query(0, ge=0),
                session: Session = Depends(get_tenant_db),
                principal: Principal = Depends(require_roles("tenant_admin", "site_admin", "energy_engineer", "ot_engineer", "viewer"))):
    query = select(Asset).where(Asset.tenant_id == principal.tenant_id)
    if site_id:
        require_site(session, principal, site_id)
        query = query.where(Asset.site_id == site_id)
    elif not principal.roles.intersection({"platform_admin", "tenant_admin"}) and "*" not in principal.site_ids:
        query = query.where(Asset.site_id.in_([UUID(value) for value in principal.site_ids]))
    records = session.scalars(query.order_by(Asset.name).limit(limit).offset(offset)).all()
    return [read_record(AssetRead, row, "Asset") for row in records]


@router.get("/assets/{asset_id}", response_model=AssetRead)
def get_asset(asset_id: UUID, session: Session = Depends(get_tenant_db),
              principal: Principal = Depends(require_roles("tenant_admin", "site_admin", "energy_engineer", "ot_engineer", "viewer"))):
    entity = session.scalar(select(Asset).where(Asset.asset_id == asset_id, Asset.tenant_id == principal.tenant_id))
    if entity is None:
        raise HTTPException(status_code=404, detail="Asset not found")
    assert_site_access(principal, entity.site_id)
    return read_record(AssetRead, entity, "Asset")


@router.post("/devices", response_model=DeviceRead, status_code=status.HTTP_201_CREATED)
def create_device(payload: DeviceCreate, session: Session = Depends(get_tenant_db),
                  principal: Principal = Depends(require_roles("tenant_admin", "site_admin", "ot_engineer"))):
    require_site(session, principal, payload.site_id)
    if payload.asset_id:
        asset = session.scalar(select(Asset).where(
            Asset.asset_id == payload.asset_id, Asset.tenant_id == principal.tenant_id, Asset.site_id == payload.site_id
        ))
        if asset is None:
            raise HTTPException(status_code=422, detail="Device asset must belong to the same tenant and site")
    now = utc_now()
    entity = Device(
        device_id=uuid4(), tenant_id=principal.tenant_id, site_id=payload.site_id, asset_id=payload.asset_id,
        device_type=payload.device_type, protocol=payload.protocol, manufacturer=payload.manufacturer,
        model=payload.model, firmware_version=payload.firmware_version, register_map_version=payload.register_map_version,
        connection_profile_ref=payload.connection_profile_ref, credential_ref=payload.credential_ref,
        communication_state="UNKNOWN", created_at=now, updated_at=now,
    )
    read_record(DeviceRead, entity, "Device")
    session.add(entity)
    commit_or_conflict(session)
    return read_record(DeviceRead, entity, "Device")


@router.get("/devices", response_model=list[DeviceRead])
def list_devices(site_id: UUID | None = None, limit: int = Query(100, ge=1, le=500), offset: int = Query(0, ge=0),
                 session: Session = Depends(get_tenant_db),
                 principal: Principal = Depends(require_roles("tenant_admin", "site_admin", "energy_engineer", "ot_engineer", "viewer"))):
    query = select(Device).where(Device.tenant_id == principal.tenant_id)
    if site_id:
        require_site(session, principal, site_id)
        query = query.where(Device.site_id == site_id)
    elif not principal.roles.intersection({"platform_admin", "tenant_admin"}) and "*" not in principal.site_ids:
        query = query.where(Device.site_id.in_([UUID(value) for value in principal.site_ids]))
    records = session.scalars(query.order_by(Device.device_id).limit(limit).offset(offset)).all()
    return [read_record(DeviceRead, row, "Device") for row in records]


@router.post("/signals", response_model=SignalRead, status_code=status.HTTP_201_CREATED)
def create_signal(payload: SignalCreate, session: Session = Depends(get_tenant_db),
                  principal: Principal = Depends(require_roles("tenant_admin", "site_admin", "energy_engineer"))):
    require_site(session, principal, payload.site_id)
    asset = session.scalar(select(Asset).where(
        Asset.asset_id == payload.asset_id, Asset.tenant_id == principal.tenant_id, Asset.site_id == payload.site_id
    ))
    if asset is None:
        raise HTTPException(status_code=422, detail="Signal asset must belong to the same tenant and site")
    entity = Signal(
        signal_id=uuid4(), tenant_id=principal.tenant_id, site_id=payload.site_id, asset_id=payload.asset_id,
        semantic_name=payload.semantic_name, display_name=payload.display_name, description=payload.description,
        quantity_kind=payload.quantity_kind, unit=payload.unit, value_type=payload.value_type,
        direction=payload.direction, ac_dc=payload.ac_dc, phase=payload.phase, valid_range=payload.valid_range,
        expected_period_ms=payload.expected_period_ms, provenance_policy=payload.provenance_policy,
        source_protocols=payload.source_protocols, calibration_required=payload.calibration_required, created_at=utc_now(),
    )
    read_record(SignalRead, entity, "Signal")
    session.add(entity)
    commit_or_conflict(session)
    return read_record(SignalRead, entity, "Signal")


@router.get("/signals", response_model=list[SignalRead])
def list_signals(site_id: UUID | None = None, asset_id: UUID | None = None,
                 limit: int = Query(100, ge=1, le=500), offset: int = Query(0, ge=0),
                 session: Session = Depends(get_tenant_db),
                 principal: Principal = Depends(require_roles("tenant_admin", "site_admin", "energy_engineer", "ot_engineer", "viewer"))):
    query = select(Signal).where(Signal.tenant_id == principal.tenant_id)
    if site_id:
        require_site(session, principal, site_id)
        query = query.where(Signal.site_id == site_id)
    elif not principal.roles.intersection({"platform_admin", "tenant_admin"}) and "*" not in principal.site_ids:
        query = query.where(Signal.site_id.in_([UUID(value) for value in principal.site_ids]))
    if asset_id:
        query = query.where(Signal.asset_id == asset_id)
    records = session.scalars(query.order_by(Signal.semantic_name).limit(limit).offset(offset)).all()
    return [read_record(SignalRead, row, "Signal") for row in records]



class MeasurementEventCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    event_id: UUID
    site_id: UUID
    asset_id: UUID
    device_id: UUID | None = None
    signal_id: UUID
    timestamp_device: datetime | None = None
    timestamp_acquired: datetime
    sequence_number: int | None = Field(default=None, ge=0)
    source_protocol: Literal["MODBUS_RTU", "MODBUS_TCP", "CAN", "OPC_UA", "ANALOG", "DIGITAL", "OEM_API", "MQTT", "SIMULATION", "SERIAL", "I2C", "ONEWIRE", "UNKNOWN"]
    register_map_version: str | None = Field(default=None, max_length=128)
    value: Any
    value_raw: Any | None = None
    raw_scale: float | None = None
    unit: str = Field(min_length=1, max_length=32)
    quality: Literal["GOOD", "UNCERTAIN", "BAD", "STALE", "NOT_AVAILABLE"]
    provenance: Literal["MEASURED", "OEM_REPORTED", "ESTIMATED", "FORECAST", "SIMULATED", "COMMANDED"]
    uncertainty: dict[str, Any] | None = None
    calibration_ref: str | None = Field(default=None, max_length=512)
    source_timestamp_offset_ms: float | None = None
    correlation_id: str | None = Field(default=None, max_length=128)

    @field_validator("timestamp_device", "timestamp_acquired")
    @classmethod
    def timestamps_must_be_timezone_aware(cls, value):
        if value is not None and (value.tzinfo is None or value.utcoffset() is None):
            raise ValueError("measurement timestamps must include a timezone offset")
        return value.astimezone(timezone.utc) if value is not None else value


class MeasurementEventRead(ReadModel):
    schema_version: Literal["1.0"] = "1.0"
    event_id: UUID
    tenant_id: UUID
    site_id: UUID
    asset_id: UUID
    device_id: UUID | None
    signal_id: UUID
    timestamp_device: datetime | None
    timestamp_acquired: datetime
    timestamp_received: datetime
    sequence_number: int | None
    source_protocol: str
    register_map_version: str | None
    value: Any
    value_raw: Any | None
    raw_scale: float | None
    unit: str
    quality: str
    provenance: str
    uncertainty: dict[str, Any] | None
    calibration_ref: str | None
    source_timestamp_offset_ms: float | None
    correlation_id: str | None

    @field_validator("timestamp_device", "timestamp_acquired", "timestamp_received", mode="before")
    @classmethod
    def normalize_measurement_timestamps(cls, value):
        if isinstance(value, datetime) and value.tzinfo is None:
            return value.replace(tzinfo=timezone.utc)
        return value


def value_matches_signal_type(value: Any, value_type: str) -> bool:
    if value_type == "NUMBER":
        return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(float(value))
    if value_type == "INTEGER":
        return isinstance(value, int) and not isinstance(value, bool)
    if value_type == "BOOLEAN":
        return isinstance(value, bool)
    if value_type == "STRING":
        return isinstance(value, str)
    return False


def _normalise_measurement_value(value):
    if isinstance(value, datetime):
        if value.tzinfo is None or value.utcoffset() is None:
            value = value.replace(tzinfo=timezone.utc)
        return value.astimezone(timezone.utc)
    return value


def _same_measurement(existing: MeasurementEvent, payload: MeasurementEventCreate) -> bool:
    """Return true only when a repeated event_id carries the same measurement."""
    fields = (
        "site_id", "asset_id", "device_id", "signal_id", "timestamp_device",
        "timestamp_acquired", "sequence_number", "source_protocol",
        "register_map_version", "value", "value_raw", "raw_scale", "unit",
        "quality", "provenance", "uncertainty", "calibration_ref",
        "source_timestamp_offset_ms", "correlation_id",
    )
    return all(
        _normalise_measurement_value(getattr(existing, field))
        == _normalise_measurement_value(getattr(payload, field))
        for field in fields
    )


@router.post("/measurements", response_model=MeasurementEventRead, status_code=status.HTTP_201_CREATED)
def ingest_measurement(
    payload: MeasurementEventCreate,
    response: Response,
    session: Session = Depends(get_tenant_db),
    principal: Principal = Depends(require_roles("telemetry_ingestor", "ot_engineer")),
):
    # MQTT QoS 1 is at-least-once. Make retries idempotent after an ambiguous
    # HTTP timeout, while rejecting reuse of an event_id for different content.
    existing = session.scalar(select(MeasurementEvent).where(
        MeasurementEvent.event_id == payload.event_id,
        MeasurementEvent.tenant_id == principal.tenant_id,
    ))
    if existing is not None:
        assert_site_access(principal, existing.site_id)
        if not _same_measurement(existing, payload):
            raise HTTPException(status_code=409, detail="event_id already exists with different measurement content")
        response.status_code = status.HTTP_200_OK
        return read_record(MeasurementEventRead, existing, "MeasurementEvent")

    require_site(session, principal, payload.site_id)

    asset = session.scalar(select(Asset).where(
        Asset.asset_id == payload.asset_id,
        Asset.tenant_id == principal.tenant_id,
        Asset.site_id == payload.site_id,
    ))
    if asset is None:
        raise HTTPException(status_code=422, detail="Measurement asset must belong to the authenticated tenant and site")

    signal = session.scalar(select(Signal).where(
        Signal.signal_id == payload.signal_id,
        Signal.tenant_id == principal.tenant_id,
        Signal.site_id == payload.site_id,
        Signal.asset_id == payload.asset_id,
    ))
    if signal is None:
        raise HTTPException(status_code=422, detail="Signal must belong to the measurement asset, tenant and site")

    if payload.device_id is not None:
        device = session.scalar(select(Device).where(
            Device.device_id == payload.device_id,
            Device.tenant_id == principal.tenant_id,
            Device.site_id == payload.site_id,
        ))
        if device is None:
            raise HTTPException(status_code=422, detail="Measurement device must belong to the authenticated tenant and site")

    if signal.unit != payload.unit:
        raise HTTPException(status_code=422, detail=f"Measurement unit must match signal unit ({signal.unit})")
    if not value_matches_signal_type(payload.value, signal.value_type):
        raise HTTPException(status_code=422, detail=f"Measurement value does not match signal value_type ({signal.value_type})")
    if payload.provenance not in signal.provenance_policy:
        raise HTTPException(status_code=422, detail="Measurement provenance is not allowed by the signal definition")
    if signal.source_protocols and payload.source_protocol not in signal.source_protocols:
        raise HTTPException(status_code=422, detail="Measurement protocol is not allowed by the signal definition")

    now = utc_now()
    entity = MeasurementEvent(
        event_id=payload.event_id,
        tenant_id=principal.tenant_id,
        site_id=payload.site_id,
        asset_id=payload.asset_id,
        device_id=payload.device_id,
        signal_id=payload.signal_id,
        timestamp_device=payload.timestamp_device,
        timestamp_acquired=payload.timestamp_acquired,
        timestamp_received=now,
        sequence_number=payload.sequence_number,
        source_protocol=payload.source_protocol,
        register_map_version=payload.register_map_version,
        value=payload.value,
        value_raw=payload.value_raw,
        raw_scale=payload.raw_scale,
        unit=payload.unit,
        quality=payload.quality,
        provenance=payload.provenance,
        uncertainty=payload.uncertainty,
        calibration_ref=payload.calibration_ref,
        source_timestamp_offset_ms=payload.source_timestamp_offset_ms,
        correlation_id=payload.correlation_id,
    )
    read_record(MeasurementEventRead, entity, "MeasurementEvent")
    session.add(entity)
    commit_or_conflict(session)
    return read_record(MeasurementEventRead, entity, "MeasurementEvent")


@router.get("/measurements", response_model=list[MeasurementEventRead])
def list_measurements(
    site_id: UUID | None = None,
    asset_id: UUID | None = None,
    signal_id: UUID | None = None,
    from_acquired: datetime | None = None,
    to_acquired: datetime | None = None,
    limit: int = Query(500, ge=1, le=5000),
    offset: int = Query(0, ge=0),
    session: Session = Depends(get_tenant_db),
    principal: Principal = Depends(require_roles("tenant_admin", "site_admin", "energy_engineer", "ot_engineer", "viewer", "telemetry_ingestor")),
):
    if from_acquired and (from_acquired.tzinfo is None or from_acquired.utcoffset() is None):
        raise HTTPException(status_code=422, detail="from_acquired must include a timezone offset")
    if to_acquired and (to_acquired.tzinfo is None or to_acquired.utcoffset() is None):
        raise HTTPException(status_code=422, detail="to_acquired must include a timezone offset")
    if from_acquired and to_acquired and from_acquired > to_acquired:
        raise HTTPException(status_code=422, detail="from_acquired must not be later than to_acquired")

    query = select(MeasurementEvent).where(MeasurementEvent.tenant_id == principal.tenant_id)
    if site_id:
        require_site(session, principal, site_id)
        query = query.where(MeasurementEvent.site_id == site_id)
    elif not principal.roles.intersection({"platform_admin", "tenant_admin"}) and "*" not in principal.site_ids:
        query = query.where(MeasurementEvent.site_id.in_([UUID(value) for value in principal.site_ids]))
    if asset_id:
        query = query.where(MeasurementEvent.asset_id == asset_id)
    if signal_id:
        query = query.where(MeasurementEvent.signal_id == signal_id)
    if from_acquired:
        query = query.where(MeasurementEvent.timestamp_acquired >= from_acquired.astimezone(timezone.utc))
    if to_acquired:
        query = query.where(MeasurementEvent.timestamp_acquired <= to_acquired.astimezone(timezone.utc))

    records = session.scalars(
        query.order_by(MeasurementEvent.timestamp_acquired.desc(), MeasurementEvent.event_id)
        .limit(limit).offset(offset)
    ).all()
    return [read_record(MeasurementEventRead, row, "MeasurementEvent") for row in records]
