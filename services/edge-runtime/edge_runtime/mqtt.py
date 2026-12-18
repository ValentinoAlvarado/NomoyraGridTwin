from __future__ import annotations

import os
import ssl
from dataclasses import dataclass
from pathlib import Path
from threading import Event

import paho.mqtt.client as mqtt
from paho.mqtt.enums import CallbackAPIVersion


def _truthy(name: str, default: str = "false") -> bool:
    return os.getenv(name, default).strip().lower() in {"1", "true", "yes", "on"}


@dataclass(frozen=True)
class MqttSettings:
    host: str = "127.0.0.1"
    port: int = 1883
    client_id: str = "nomoyra-edge-simulator"
    username: str | None = None
    password: str | None = None
    ca_file: Path | None = None
    certificate_file: Path | None = None
    key_file: Path | None = None
    allow_insecure_local: bool = False
    connect_timeout_seconds: float = 10.0
    publish_timeout_seconds: float = 10.0

    @classmethod
    def from_env(cls) -> "MqttSettings":
        return cls(
            host=os.getenv("EDGE_MQTT_HOST", "127.0.0.1"), port=int(os.getenv("EDGE_MQTT_PORT", "1883")),
            client_id=os.getenv("EDGE_MQTT_CLIENT_ID", "nomoyra-edge-simulator"),
            username=os.getenv("EDGE_MQTT_USERNAME") or None, password=os.getenv("EDGE_MQTT_PASSWORD") or None,
            ca_file=Path(os.environ["EDGE_MQTT_CA_FILE"]) if os.getenv("EDGE_MQTT_CA_FILE") else None,
            certificate_file=Path(os.environ["EDGE_MQTT_CERT_FILE"]) if os.getenv("EDGE_MQTT_CERT_FILE") else None,
            key_file=Path(os.environ["EDGE_MQTT_KEY_FILE"]) if os.getenv("EDGE_MQTT_KEY_FILE") else None,
            allow_insecure_local=_truthy("EDGE_MQTT_ALLOW_INSECURE_LOCAL"),
            connect_timeout_seconds=float(os.getenv("EDGE_MQTT_CONNECT_TIMEOUT", "10")),
            publish_timeout_seconds=float(os.getenv("EDGE_MQTT_PUBLISH_TIMEOUT", "10")),
        )

    def validate_transport(self) -> None:
        if not self.host or not 1 <= self.port <= 65535:
            raise ValueError("MQTT host and port are invalid")
        if bool(self.username) != bool(self.password):
            raise ValueError("MQTT username and password must be configured together")
        if bool(self.certificate_file) != bool(self.key_file):
            raise ValueError("MQTT client certificate and key must be configured together")
        if (self.certificate_file or self.key_file) and not self.ca_file:
            raise ValueError("MQTT client certificate/key requires a trusted CA file")
        if self.ca_file:
            if not self.ca_file.is_file():
                raise ValueError("MQTT CA certificate file does not exist")
            if self.certificate_file and not self.certificate_file.is_file():
                raise ValueError("MQTT client certificate file does not exist")
            if self.key_file and not self.key_file.is_file():
                raise ValueError("MQTT client key file does not exist")
        else:
            loopback = self.host.lower() in {"localhost", "127.0.0.1", "::1"}
            if not (loopback and self.allow_insecure_local):
                raise ValueError("MQTT TLS CA is required. Plaintext is permitted only for an explicitly enabled loopback development broker.")


class MqttPublisher:
    def __init__(self, settings: MqttSettings):
        settings.validate_transport()
        self.settings = settings
        self._connected = Event()
        self._connect_error: RuntimeError | None = None
        self.client = mqtt.Client(
            callback_api_version=CallbackAPIVersion.VERSION2,
            client_id=settings.client_id,
            protocol=mqtt.MQTTv5,
        )
        self.client.on_connect = self._on_connect
        if settings.username:
            self.client.username_pw_set(settings.username, settings.password)
        if settings.ca_file:
            self.client.tls_set(
                ca_certs=str(settings.ca_file),
                certfile=str(settings.certificate_file) if settings.certificate_file else None,
                keyfile=str(settings.key_file) if settings.key_file else None,
                cert_reqs=ssl.CERT_REQUIRED,
                tls_version=ssl.PROTOCOL_TLS_CLIENT,
            )

    def _on_connect(self, client, userdata, flags, reason_code, properties):
        if int(reason_code) == 0:
            self._connected.set()
        else:
            self._connect_error = RuntimeError(f"MQTT broker rejected connection: {reason_code}")
            self._connected.set()

    def connect(self) -> None:
        result = self.client.connect(self.settings.host, self.settings.port, keepalive=30)
        if result != mqtt.MQTT_ERR_SUCCESS:
            raise RuntimeError(f"MQTT connection could not start: {mqtt.error_string(result)}")
        self.client.loop_start()
        if not self._connected.wait(self.settings.connect_timeout_seconds):
            self.client.loop_stop()
            raise TimeoutError("Timed out waiting for MQTT CONNACK")
        if self._connect_error:
            self.client.loop_stop()
            raise self._connect_error

    def publish(self, topic: str, payload: str) -> None:
        info = self.client.publish(topic, payload=payload, qos=1, retain=False)
        if info.rc != mqtt.MQTT_ERR_SUCCESS:
            raise RuntimeError(f"MQTT publish could not start: {mqtt.error_string(info.rc)}")
        info.wait_for_publish(timeout=self.settings.publish_timeout_seconds)
        if not info.is_published():
            raise TimeoutError(f"MQTT QoS 1 acknowledgement timed out for {topic}")

    def close(self) -> None:
        try:
            self.client.disconnect()
        finally:
            self.client.loop_stop()

    def __enter__(self) -> "MqttPublisher":
        self.connect()
        return self

    def __exit__(self, exc_type, exc, traceback) -> None:
        self.close()
