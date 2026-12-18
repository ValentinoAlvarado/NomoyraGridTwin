# Contratos de datos canónicos

## 1. Identidad

| Identificador | Regla |
|---|---|
| tenant_id | Identidad estable de organización/espacio |
| site_id | Instalación física, zona horaria IANA y configuración |
| asset_id | Clave maestra del activo; enlaza físico, registros, modelos y escena |
| device_id | Equipo de comunicación, firmware, protocolo y mapa versionado |
| signal_id | Nombre semántico, unidad SI, convención de signo, rango y frecuencia |
| event_id / measurement_event_id | Identidad única de muestra o evento |
| model_id + version | Código/artefacto, parámetros, hash, dominio y validez |
| parameter_set_id | Conjunto versionado de parámetros |
| scene_asset_id | asset_id asociado a prim_path, URI, transformación y geometría |
| scenario_id | Estado base, horizonte, perturbaciones y versiones |
| command_id | Intento/comando, actor, aprobación, límites, expiración, ACK y estado final |
| test_id | Procedimiento, instrumentos, calibración, operador y evidencia |

Se prefieren UUID/ULID estables. Los identificadores no se derivan de nombres de archivo, direcciones IP, etiquetas visuales ni posiciones de la escena.

## 2. Sobre de medición

Ejemplo ilustrativo del contrato; los valores son placeholders, no mediciones reales:

```json
{
  "schema_version": "1.0",
  "event_id": "<ULID>",
  "tenant_id": "<UUID>",
  "site_id": "<UUID>",
  "asset_id": "<UUID>",
  "device_id": "<UUID>",
  "signal_id": "<UUID>",
  "timestamp_device": "2026-11-29T12:00:00.000Z",
  "timestamp_acquired": "2026-11-29T12:00:00.010Z",
  "timestamp_received": "2026-11-29T12:00:00.120Z",
  "sequence_number": 18422,
  "source_protocol": "modbus_tcp",
  "register_map_version": "<vendor-model-fw-map-version>",
  "value_raw": 1234,
  "raw_scale": 0.1,
  "value": 123.4,
  "unit": "V",
  "quality": "GOOD",
  "provenance": "MEASURED",
  "calibration_ref": null
}
```

### Calidad

Valores permitidos: `GOOD`, `UNCERTAIN`, `BAD`, `STALE`, `NOT_AVAILABLE`.

### Procedencia

Valores permitidos: `MEASURED`, `OEM_REPORTED`, `ESTIMATED`, `FORECAST`, `SIMULATED`, `COMMANDED`.

Nunca se muestran datos estimados, de forecast o simulados como si fueran medidos. La calidad y procedencia deben propagarse hasta API, UI, almacenamiento y visualización 3D.

## 3. Tiempo

- Persistir internamente UTC y presentar en la zona horaria IANA del site.
- Conservar por separado tiempo del dispositivo, tiempo de adquisición Edge y tiempo de recepción backend.
- Monitorizar offset y salud del reloj Edge.
- NTP suele bastar para telemetría EMS; PTP sólo si pruebas sincronizadas o medición rápida lo requieren.
- Datos fuera de secuencia, con reloj degradado o mapa desconocido reciben calidad degradada; no se corrigen silenciosamente valores históricos.
- OpenUSD conserva metadata estable y geometría versionada. El estado dinámico proviene de API/stream, no de una copia USD que se convierta en fuente de verdad.

## 4. Requisitos de medición

La frecuencia de telemetría energética de 1 Hz es un objetivo inicial, no una obligación universal. La caracterización dinámica puede requerir 10–100 Hz si el ensayo lo exige; waveform/calidad de energía requiere analizador dedicado y método apropiado.

Rangos, precisión, resolución efectiva, aislamiento, categoría de sobretensión, EMC, frecuencia, sincronización y calibración se definen por punto de medición una vez cerradas topología, uso, corriente y presupuesto de incertidumbre. No imponer un rango o clase universal a todos los canales.

## 5. Persistencia y transporte

- PostgreSQL es la fuente relacional canónica.
- MQTT 5/TLS transporta eventos con ACL y reglas de QoS/retención deliberadas.
- Modbus/CAN/API OEM son interfaces de campo documentadas.
- OPC UA es opcional.
- Grafana consulta fuentes autorizadas; no es la UI principal de producto.


## Versioned schema package

The machine-readable baseline is maintained in packages/contracts/. It contains JSON Schema Draft 2020-12 definitions for Asset, Signal, Measurement Event, Model Manifest, Command Intent, Authorized Command Envelope and Command Result, plus examples and CI validation.

Schemas validate document shape and basic field constraints. They do not replace runtime checks for freshness, expiry ordering, RBAC, sequence monotonicity, OEM limits, signature verification, authorization or physical interlocks.
