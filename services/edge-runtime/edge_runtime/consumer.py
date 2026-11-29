from __future__ import annotations

import ipaddress
import json
import logging
import os
import sqlite3
import ssl
import urllib.error
import urllib.request
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlsplit
from uuid import UUID

import paho.mqtt.client as mqtt
from jsonschema import Draft202012Validator, FormatChecker
from paho.mqtt.enums import CallbackAPIVersion
from paho.mqtt.packettypes import PacketTypes
from paho.mqtt.properties import Properties

from edge_runtime.mqtt import MqttSettings


LOGGER = logging.getLogger("nomoyra.edge.ingestion")


class RetryableIngestError(RuntimeError):
    """The MQTT message must remain unacknowledged and be retried."""


class GatewayAuthorizationError(RetryableIngestError):
    """The configured gateway identity is not accepted by Platform API."""


@dataclass(frozen=True)
class IngestSettings:
    api_url: str
    bearer_token: str
    tenant_id: str
    timeout_seconds: float = 10.0

    @classmethod
    def from_env(cls) -> "IngestSettings":
        api_url = os.getenv("EDGE_INGEST_API_URL", "http://127.0.0.1:8000/v1/measurements").strip()
        token = os.getenv("EDGE_INGEST_BEARER_TOKEN", "").strip()
        tenant = os.getenv("EDGE_INGEST_TENANT_ID", "").strip()
        if not token:
            raise ValueError("EDGE_INGEST_BEARER_TOKEN is required; load it from the identity provider at runtime")
        try:
            tenant = str(UUID(tenant))
        except (ValueError, TypeError, AttributeError) as exc:
            raise ValueError("EDGE_INGEST_TENANT_ID must be a UUID") from exc
        parsed = urlsplit(api_url)
        if parsed.scheme not in {"http", "https"} or not parsed.hostname:
            raise ValueError("EDGE_INGEST_API_URL must be an absolute HTTP(S) URL")
        if parsed.scheme != "https":
            hostname = parsed.hostname.lower()
            loopback = hostname in {"localhost", "127.0.0.1", "::1"}
            try:
                loopback = loopback or ipaddress.ip_address(hostname).is_loopback
            except ValueError:
                pass
            if not loopback:
                raise ValueError("Bearer tokens require HTTPS except for an explicitly local loopback API")
        return cls(
            api_url=api_url,
            bearer_token=token,
            tenant_id=tenant,
            timeout_seconds=float(os.getenv("EDGE_INGEST_HTTP_TIMEOUT", "10")),
        )


class QuarantineStore:
    """Durable quarantine for permanently rejected MQTT messages."""

    def __init__(self, path: str | Path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with sqlite3.connect(self.path, timeout=10) as connection:
            connection.execute("PRAGMA journal_mode=WAL")
            connection.execute("PRAGMA synchronous=FULL")
            connection.execute("""
                CREATE TABLE IF NOT EXISTS edge_quarantine (
                    quarantine_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    topic TEXT NOT NULL,
                    payload TEXT NOT NULL,
                    reason TEXT NOT NULL,
                    api_status INTEGER,
                    received_at TEXT NOT NULL
                )
            """)

    def put(self, topic: str, payload: str, reason: str, api_status: int | None = None) -> None:
        with sqlite3.connect(self.path, timeout=10) as connection:
            connection.execute("PRAGMA synchronous=FULL")
            connection.execute(
                """INSERT INTO edge_quarantine(topic, payload, reason, api_status, received_at)
                   VALUES (?, ?, ?, ?, ?)""",
                (topic, payload, reason[:1000], api_status, datetime.now(timezone.utc).isoformat()),
            )

    def count(self) -> int:
        with sqlite3.connect(self.path, timeout=10) as connection:
            return int(connection.execute("SELECT COUNT(*) FROM edge_quarantine").fetchone()[0])


def _measurement_validator() -> Draft202012Validator:
    root = Path(__file__).resolve().parents[3]
    schema_path = root / "packages/contracts/schemas/nomoyra-contracts.schema.json"
    document = json.loads(schema_path.read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(document)
    wrapper = {"$schema": document["$schema"], "$defs": document["$defs"], "$ref": "#/$defs/MeasurementEvent"}
    return Draft202012Validator(wrapper, format_checker=FormatChecker())


def parse_measurement_topic(topic: str) -> dict[str, str]:
    parts = topic.split("/")
    if (
        len(parts) != 11
        or parts[0] != "nomoyra"
        or parts[1] != "v1"
        or parts[2] != "tenants"
        or parts[4] != "sites"
        or parts[6] != "assets"
        or parts[8] != "signals"
        or parts[10] != "measurements"
    ):
        raise ValueError("MQTT topic does not match the canonical measurement topic structure")
    identifiers = {
        "tenant_id": parts[3],
        "site_id": parts[5],
        "asset_id": parts[7],
        "signal_id": parts[9],
    }
    for name, value in identifiers.items():
        try:
            canonical = str(UUID(value))
        except ValueError as exc:
            raise ValueError(f"MQTT topic {name} is not a UUID") from exc
        if canonical != value.lower():
            raise ValueError(f"MQTT topic {name} must use canonical UUID notation")
        identifiers[name] = canonical
    return identifiers


def to_api_measurement(event: dict) -> dict:
    """Remove server-owned fields; tenant scope is derived from the verified JWT."""
    body = dict(event)
    for field in ("schema_version", "tenant_id", "timestamp_received"):
        body.pop(field, None)
    return body


class IngestProcessor:
    def __init__(self, settings: IngestSettings, quarantine: QuarantineStore):
        self.settings = settings
        self.quarantine = quarantine
        self.validator = _measurement_validator()

    def _http_post(self, event: dict) -> tuple[int, dict | None]:
        request = urllib.request.Request(
            self.settings.api_url,
            data=json.dumps(to_api_measurement(event), ensure_ascii=False, allow_nan=False).encode("utf-8"),
            headers={
                "Authorization": f"Bearer {self.settings.bearer_token}",
                "Content-Type": "application/json",
                "Accept": "application/json",
            },
            method="POST",
        )
        try:
            with urllib.request.urlopen(request, timeout=self.settings.timeout_seconds) as response:
                body = response.read(1024 * 1024)
                parsed = json.loads(body.decode("utf-8")) if body else None
                return int(response.status), parsed
        except urllib.error.HTTPError as exc:
            body = exc.read(4096)
            try:
                parsed = json.loads(body.decode("utf-8")) if body else None
            except (UnicodeDecodeError, json.JSONDecodeError):
                parsed = None
            return int(exc.code), parsed
        except (urllib.error.URLError, TimeoutError, OSError) as exc:
            raise RetryableIngestError("Platform API transport failed; MQTT delivery remains pending") from exc

    def process(self, topic: str, payload: bytes, *, retained: bool = False) -> str:
        raw = payload.decode("utf-8", errors="replace")
        if retained:
            self.quarantine.put(topic, raw, "Retained measurement messages are not accepted")
            return "quarantined"

        try:
            topic_ids = parse_measurement_topic(topic)
            event = json.loads(raw)
            if not isinstance(event, dict):
                raise ValueError("MQTT payload must be a JSON object")
            errors = sorted(self.validator.iter_errors(event), key=lambda error: list(error.path))
            if errors:
                raise ValueError("; ".join(error.message for error in errors))
            for field, topic_value in topic_ids.items():
                if str(UUID(str(event.get(field)))) != topic_value:
                    raise ValueError(f"MQTT topic/payload mismatch for {field}")
            if topic_ids["tenant_id"] != self.settings.tenant_id:
                raise ValueError("MQTT message tenant is outside this gateway process scope")
        except (UnicodeDecodeError, json.JSONDecodeError, ValueError, TypeError) as exc:
            self.quarantine.put(topic, raw, f"Invalid measurement envelope: {exc}")
            return "quarantined"

        try:
            status_code, response_body = self._http_post(event)
        except RetryableIngestError:
            raise
        except Exception as exc:
            raise RetryableIngestError("Unexpected Platform API client failure; MQTT delivery remains pending") from exc

        if status_code in (200, 201):
            if not isinstance(response_body, dict) or response_body.get("event_id") != event.get("event_id"):
                raise RetryableIngestError("Platform API response did not confirm the event_id")
            return "accepted"
        if status_code in (401, 403):
            raise GatewayAuthorizationError(
                f"Platform API rejected gateway identity with HTTP {status_code}; message was not acknowledged"
            )
        if status_code in (408, 425, 429) or status_code >= 500:
            raise RetryableIngestError(
                f"Platform API returned HTTP {status_code}; MQTT message was not acknowledged"
            )
        if 400 <= status_code < 500:
            self.quarantine.put(
                topic,
                raw,
                f"Platform API permanently rejected the measurement (HTTP {status_code})",
                api_status=status_code,
            )
            return "quarantined"
        raise RetryableIngestError(
            f"Unexpected Platform API HTTP status {status_code}; MQTT message was not acknowledged"
        )


class MqttMeasurementConsumer:
    def __init__(
        self,
        mqtt_settings: MqttSettings,
        ingest_settings: IngestSettings,
        processor: IngestProcessor,
        *,
        session_expiry_seconds: int = 86400,
    ):
        mqtt_settings.validate_transport()
        self.mqtt_settings = mqtt_settings
        self.ingest_settings = ingest_settings
        self.processor = processor
        self.session_expiry_seconds = session_expiry_seconds
        self.fatal_error: Exception | None = None
        self.client = mqtt.Client(
            callback_api_version=CallbackAPIVersion.VERSION2,
            client_id=mqtt_settings.client_id,
            protocol=mqtt.MQTTv5,
            manual_ack=True,
        )
        self.client.on_connect = self._on_connect
        self.client.on_message = self._on_message
        if mqtt_settings.username:
            self.client.username_pw_set(mqtt_settings.username, mqtt_settings.password)
        if mqtt_settings.ca_file:
            self.client.tls_set(
                ca_certs=str(mqtt_settings.ca_file),
                certfile=str(mqtt_settings.certificate_file) if mqtt_settings.certificate_file else None,
                keyfile=str(mqtt_settings.key_file) if mqtt_settings.key_file else None,
                cert_reqs=ssl.CERT_REQUIRED,
                tls_version=ssl.PROTOCOL_TLS_CLIENT,
            )

    @property
    def topic_filter(self) -> str:
        return (
            f"nomoyra/v1/tenants/{self.ingest_settings.tenant_id}"
            "/sites/+/assets/+/signals/+/measurements"
        )

    def _on_connect(self, client, userdata, flags, reason_code, properties):
        if int(reason_code) != 0:
            self.fatal_error = RuntimeError(f"MQTT broker rejected subscriber connection: {reason_code}")
            client.disconnect()
            return
        result, _mid = client.subscribe(self.topic_filter, qos=1)
        if result != mqtt.MQTT_ERR_SUCCESS:
            self.fatal_error = RuntimeError(f"MQTT tenant-scoped subscription failed: {mqtt.error_string(result)}")
            client.disconnect()

    def _on_message(self, client, userdata, message):
        if message.qos < 1:
            self.processor.quarantine.put(
                message.topic,
                bytes(message.payload).decode("utf-8", errors="replace"),
                "QoS 0 telemetry is rejected; publish at QoS 1 or higher",
            )
            return
        try:
            outcome = self.processor.process(
                message.topic,
                bytes(message.payload),
                retained=bool(message.retain),
            )
        except RetryableIngestError as exc:
            self.fatal_error = exc
            LOGGER.error("%s", exc)
            client.disconnect()
            return
        if outcome in {"accepted", "quarantined"}:
            result = client.ack(message.mid, message.qos)
            if result != mqtt.MQTT_ERR_SUCCESS:
                self.fatal_error = RuntimeError(
                    f"MQTT acknowledgement failed for message {message.mid}: {mqtt.error_string(result)}"
                )
                client.disconnect()

    def run(self) -> None:
        properties = Properties(PacketTypes.CONNECT)
        properties.SessionExpiryInterval = self.session_expiry_seconds
        self.client.connect(
            self.mqtt_settings.host,
            self.mqtt_settings.port,
            keepalive=30,
            clean_start=False,
            properties=properties,
        )
        try:
            self.client.loop_forever(retry_first_connection=True)
        except KeyboardInterrupt:
            self.client.disconnect()
        if self.fatal_error is not None:
            raise self.fatal_error
