# Desarrollo — Edge Acquisition Runtime

El primer paquete del Edge runtime se desarrolla en services/edge-runtime/. Es simulation-first y no habilita hardware real.

## Responsabilidades

1. Cargar un perfil de señal versionado.
2. Leer desde una fuente/adaptador; la entrega inicial usa un generador sintético.
3. Normalizar unidad, timestamps, secuencia, calidad y procedencia.
4. Validar el evento con el contrato MeasurementEvent de packages/contracts.
5. Persistir en un outbox SQLite local.
6. Publicar a MQTT 5 con QoS 1 y TLS para brokers no locales.

La fuente de verdad de contratos sigue siendo packages/contracts; no crear un segundo schema en Edge.

## Primer transporte local

El broker Mosquitto opcional está en infra/mqtt/compose.yaml. La configuración anónima sin TLS es exclusiva para loopback de desarrollo. Producción requiere TLS con CA confiable, ACL por identidad y topics y gestión externa de credenciales.

## Integración pendiente

El broker recibe mensajes, pero esta entrega no incorpora todavía un consumidor MQTT que los valide y persista en PostgreSQL. Esa integración necesita resolver la identidad confiable del gateway/tenant, ACL, deduplicación por event_id, validación del registro Site/Asset/Device/Signal y aplicación del contexto RLS. No se debe omitir autenticación ni escribir a PostgreSQL como superusuario.

No se habilitan drivers Modbus/CAN, registros escribibles ni comandos. Cada protocolo real se añadirá tras recibir equipo, firmware, manual y mapa OEM versionado.

## Verificación

    $env:PYTHONPATH = Join-Path $PWD "services\\edge-runtime"
    python -m pytest services/edge-runtime/tests -q
    python -m edge_runtime.cli simulate --count 10
    python -m edge_runtime.cli status


## Estado de la integración MQTT → Platform API

El consumidor ya está implementado y su CI pasa en Windows/Linux. Requiere un JWT RS256 emitido por el IdP real con role `telemetry_ingestor`, tenant_id y site_ids correctos. El cliente no tiene credenciales DB. Ver [NG-EDGE-IF-001](../engineering/edge-telemetry-interface.md) para semántica ACK/quarantine/retry. La configuración anónima local de Mosquitto no es adecuada para una red compartida.
