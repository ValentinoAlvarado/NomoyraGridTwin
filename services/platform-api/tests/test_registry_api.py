from uuid import uuid4
from unittest.mock import Mock

import pytest
from fastapi.testclient import TestClient
from alembic import command
from alembic.config import Config
from sqlalchemy import create_engine, inspect
from sqlalchemy.exc import OperationalError
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.core import Base, get_db, get_settings
from app.main import app, resolve_cors_origins
from app.core import get_current_principal, Principal
from app import models as _models  # noqa: F401


TENANT_ID = uuid4()
principal_state = {"value": None}


@pytest.fixture()
def client():
    principal_state["value"] = Principal(
        subject="operator-01",
        tenant_id=TENANT_ID,
        roles=frozenset({"tenant_admin", "site_admin", "energy_engineer", "ot_engineer"}),
        site_ids=frozenset({"*"}),
    )
    engine = create_engine(
        "sqlite+pysqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    TestingSession = sessionmaker(bind=engine, expire_on_commit=False)

    def override_get_db():
        with TestingSession() as session:
            yield session

    app.dependency_overrides[get_db] = override_get_db
    app.dependency_overrides[get_current_principal] = lambda: principal_state["value"]
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()
    Base.metadata.drop_all(engine)
    engine.dispose()



def test_cors_configuration_rejects_wildcard_origins():
    with pytest.raises(ValueError, match="wildcard is forbidden"):
        resolve_cors_origins("production", "*")


def test_cors_configuration_rejects_malformed_origin():
    with pytest.raises(ValueError, match="Invalid CORS origin"):
        resolve_cors_origins("production", "https://trusted.example/path")


def test_production_cors_uses_only_explicit_origins():
    assert resolve_cors_origins(
        "production",
        "https://platform.example.com,https://admin.example.com",
    ) == [
        "https://platform.example.com",
        "https://admin.example.com",
    ]


def test_platform_web_cors_allows_local_read_only_origin(client):
    response = client.options(
        "/v1/sites",
        headers={
            "Origin": "http://127.0.0.1:5173",
            "Access-Control-Request-Method": "GET",
            "Access-Control-Request-Headers": "authorization",
        },
    )

    assert response.status_code == 200
    assert response.headers["access-control-allow-origin"] == "http://127.0.0.1:5173"
    assert "GET" in response.headers["access-control-allow-methods"]
    assert "authorization" in response.headers["access-control-allow-headers"].lower()


def test_platform_web_cors_rejects_unconfigured_origin(client):
    response = client.options(
        "/v1/sites",
        headers={
            "Origin": "https://untrusted.example",
            "Access-Control-Request-Method": "GET",
            "Access-Control-Request-Headers": "authorization",
        },
    )

    assert "access-control-allow-origin" not in response.headers


def test_health_endpoints_report_live_and_ready(client):
    live = client.get("/health/live")
    ready = client.get("/health/ready")

    assert live.status_code == 200
    assert live.json() == {"status": "alive"}
    assert ready.status_code == 200
    assert ready.json() == {"status": "ready", "database": "reachable"}


def test_health_ready_returns_503_without_leaking_database_error(client):
    unavailable_session = Mock()
    unavailable_session.execute.side_effect = OperationalError(
        "SELECT 1",
        {},
        RuntimeError("private database connection detail"),
    )

    def override_unavailable_db():
        yield unavailable_session

    app.dependency_overrides[get_db] = override_unavailable_db
    response = client.get("/health/ready")

    assert response.status_code == 503
    assert response.json() == {"detail": "Database unavailable"}
    assert "private database connection detail" not in response.text


def test_site_asset_device_signal_registration_flow(client):
    site_response = client.post("/v1/sites", json={
        "name": "Nomoyra demo site",
        "timezone": "America/Lima",
        "profile": "NG-DEMO-165",
        "configuration_version": "demo-0.1",
        "attributes": {"country": "PE"},
    })
    assert site_response.status_code == 201, site_response.text
    site = site_response.json()
    assert site["tenant_id"] == str(TENANT_ID)
    assert site["profile"] == "NG-DEMO-165"

    asset_response = client.post("/v1/assets", json={
        "site_id": site["site_id"],
        "asset_type": "PV_MODULE",
        "name": "CSUN165-36M",
        "manufacturer": "CSUN",
        "model": "CSUN165-36M",
        "attributes": {"rated_power_wp": 165},
    })
    assert asset_response.status_code == 201, asset_response.text
    asset = asset_response.json()

    device_response = client.post("/v1/devices", json={
        "site_id": site["site_id"],
        "asset_id": asset["asset_id"],
        "device_type": "POWER_METER",
        "protocol": "MODBUS_TCP",
        "connection_profile_ref": "vault-ref://nomoyra/test/meter",
        "credential_ref": "secret-ref://nomoyra/test/meter",
    })
    assert device_response.status_code == 201, device_response.text
    assert device_response.json()["credential_ref"].startswith("secret-ref://")

    signal_response = client.post("/v1/signals", json={
        "site_id": site["site_id"],
        "asset_id": asset["asset_id"],
        "semantic_name": "pv.dc.voltage",
        "quantity_kind": "VOLTAGE",
        "unit": "V",
        "value_type": "NUMBER",
        "direction": "NOT_APPLICABLE",
        "ac_dc": "DC",
        "phase": "DC",
        "valid_range": {"minimum": 0, "maximum": 100},
        "expected_period_ms": 1000,
        "provenance_policy": ["MEASURED", "OEM_REPORTED"],
        "source_protocols": ["MODBUS_TCP"],
        "calibration_required": True,
    })
    assert signal_response.status_code == 201, signal_response.text
    assert signal_response.json()["semantic_name"] == "pv.dc.voltage"
    signal = signal_response.json()

    measurement_body = {
        "event_id": str(uuid4()),
        "site_id": site["site_id"],
        "asset_id": asset["asset_id"],
        "device_id": device_response.json()["device_id"],
        "signal_id": signal["signal_id"],
        "timestamp_device": "2026-11-29T12:00:00.000Z",
        "timestamp_acquired": "2026-11-29T12:00:00.010Z",
        "sequence_number": 18422,
        "source_protocol": "MODBUS_TCP",
        "register_map_version": "meter-fw-map-v1",
        "value_raw": 1234,
        "raw_scale": 0.1,
        "value": 123.4,
        "unit": "V",
        "quality": "GOOD",
        "provenance": "MEASURED",
        "uncertainty": {"kind": "ABSOLUTE", "value": 0.5, "unit": "V"},
        "calibration_ref": "CAL-CERT-REF-2026-001",
    }
    measurement_response = client.post("/v1/measurements", json=measurement_body)
    assert measurement_response.status_code == 201, measurement_response.text
    measurement = measurement_response.json()
    assert measurement["tenant_id"] == str(TENANT_ID)
    assert measurement["timestamp_received"] is not None
    assert measurement["quality"] == "GOOD"

    duplicate_response = client.post("/v1/measurements", json=measurement_body)
    assert duplicate_response.status_code == 200, duplicate_response.text
    assert duplicate_response.json() == measurement

    conflicting_replay = dict(measurement_body, value=124.0)
    conflict_response = client.post("/v1/measurements", json=conflicting_replay)
    assert conflict_response.status_code == 409

    assert len(client.get("/v1/measurements", params={"site_id": site["site_id"]}).json()) == 1

    invalid_unit = dict(measurement_body, event_id=str(uuid4()), unit="A")
    assert client.post("/v1/measurements", json=invalid_unit).status_code == 422
    invalid_provenance = dict(measurement_body, event_id=str(uuid4()), provenance="FORECAST")
    assert client.post("/v1/measurements", json=invalid_provenance).status_code == 422

    assert len(client.get("/v1/sites").json()) == 1
    assert len(client.get("/v1/assets", params={"site_id": site["site_id"]}).json()) == 1
    assert len(client.get("/v1/devices", params={"site_id": site["site_id"]}).json()) == 1
    assert len(client.get("/v1/signals", params={"asset_id": asset["asset_id"]}).json()) == 1


def test_tenant_boundary_hides_other_tenant_records(client):
    site_response = client.post("/v1/sites", json={
        "name": "Tenant A site",
        "timezone": "America/Lima",
        "profile": "NG-DEMO-165",
    })
    assert site_response.status_code == 201
    site_id = site_response.json()["site_id"]

    principal_state["value"] = Principal(
        subject="tenant-b-user",
        tenant_id=uuid4(),
        roles=frozenset({"tenant_admin"}),
        site_ids=frozenset({"*"}),
    )
    response = client.get("/v1/assets", params={"site_id": site_id})
    assert response.status_code == 404


def test_viewer_cannot_create_site(client):
    principal_state["value"] = Principal(
        subject="read-only-user",
        tenant_id=TENANT_ID,
        roles=frozenset({"viewer"}),
        site_ids=frozenset({"*"}),
    )
    response = client.post("/v1/sites", json={
        "name": "Forbidden site",
        "timezone": "America/Lima",
        "profile": "NG-DEMO-165",
    })
    assert response.status_code == 403


def test_signal_semantic_name_is_unique_per_asset(client):
    site = client.post("/v1/sites", json={
        "name": "Signal test site",
        "timezone": "America/Lima",
        "profile": "NG-DEMO-165",
    }).json()
    asset = client.post("/v1/assets", json={
        "site_id": site["site_id"],
        "asset_type": "PV_MODULE",
        "name": "PV",
    }).json()
    body = {
        "site_id": site["site_id"],
        "asset_id": asset["asset_id"],
        "semantic_name": "pv.dc.voltage",
        "quantity_kind": "VOLTAGE",
        "unit": "V",
        "value_type": "NUMBER",
        "direction": "NOT_APPLICABLE",
        "provenance_policy": ["MEASURED"],
    }
    assert client.post("/v1/signals", json=body).status_code == 201
    assert client.post("/v1/signals", json=body).status_code == 409


def test_embedded_sensor_registry_vocabulary_supports_i2c_onewire_and_relative_humidity(client):
    site = client.post("/v1/sites", json={
        "name": "Embedded node validation site",
        "timezone": "America/Lima",
        "profile": "NG-DEMO-165",
    }).json()

    pv_asset = client.post("/v1/assets", json={
        "site_id": site["site_id"],
        "asset_type": "PV_MODULE",
        "name": "CSUN165-36M",
    }).json()

    sensor_asset = client.post("/v1/assets", json={
        "site_id": site["site_id"],
        "asset_type": "TRANSDUCER",
        "name": "SHT31 ambient probe",
    }).json()

    serial_device = client.post("/v1/devices", json={
        "site_id": site["site_id"],
        "device_type": "DAQ",
        "protocol": "SERIAL",
        "manufacturer": "Espressif",
        "model": "ESP32-S3-DevKitC-1 N16R8",
        "firmware_version": "0.1.0",
    })
    assert serial_device.status_code == 201, serial_device.text

    back_temperature = client.post("/v1/signals", json={
        "site_id": site["site_id"],
        "asset_id": pv_asset["asset_id"],
        "semantic_name": "pv.module.back_temperature",
        "quantity_kind": "TEMPERATURE",
        "unit": "Cel",
        "value_type": "NUMBER",
        "direction": "NOT_APPLICABLE",
        "provenance_policy": ["MEASURED"],
        "source_protocols": ["ONEWIRE"],
        "expected_period_ms": 10000,
    })
    assert back_temperature.status_code == 201, back_temperature.text

    ambient_humidity = client.post("/v1/signals", json={
        "site_id": site["site_id"],
        "asset_id": sensor_asset["asset_id"],
        "semantic_name": "environment.relative_humidity",
        "quantity_kind": "RELATIVE_HUMIDITY",
        "unit": "%RH",
        "value_type": "NUMBER",
        "direction": "NOT_APPLICABLE",
        "valid_range": {"minimum": 0, "maximum": 100},
        "provenance_policy": ["MEASURED"],
        "source_protocols": ["I2C"],
        "expected_period_ms": 10000,
    })
    assert ambient_humidity.status_code == 201, ambient_humidity.text


def test_missing_bearer_token_is_rejected(client):
    app.dependency_overrides.pop(get_current_principal, None)
    response = client.get("/v1/sites")
    assert response.status_code == 401



def test_alembic_upgrade_and_downgrade_on_empty_sqlite_database(tmp_path, monkeypatch):
    database_file = tmp_path / "migration-validation.db"
    database_url = f"sqlite+pysqlite:///{database_file.as_posix()}"
    monkeypatch.setenv("DATABASE_URL", database_url)
    monkeypatch.setenv("MIGRATION_DATABASE_URL", database_url)
    get_settings.cache_clear()

    config = Config("services/platform-api/alembic.ini")
    try:
        command.upgrade(config, "head")
        engine = create_engine(database_url)
        try:
            tables = set(inspect(engine).get_table_names())
            assert {"sites", "assets", "devices", "signals", "measurement_events"} <= tables
        finally:
            engine.dispose()

        command.downgrade(config, "base")
        engine = create_engine(database_url)
        try:
            tables = set(inspect(engine).get_table_names())
            assert not {"sites", "assets", "devices", "signals", "measurement_events"}.intersection(tables)
        finally:
            engine.dispose()
    finally:
        get_settings.cache_clear()
