from uuid import uuid4

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.core import Base, get_db
from app.main import app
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


def test_missing_bearer_token_is_rejected(client):
    app.dependency_overrides.pop(get_current_principal, None)
    response = client.get("/v1/sites")
    assert response.status_code == 401
