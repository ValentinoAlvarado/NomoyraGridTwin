# Estado de implementación y evidencia

**Corte documental:** 29-11-2026.  
Este registro separa lo observado en el repositorio, lo probado automáticamente, lo reportado en el equipo local y lo que sólo está diseñado o declarado.

## 1. Evidencia verificada en el repositorio

| Elemento | Evidencia | Lo que no demuestra |
|---|---|---|
| Base NVIDIA Kit | Aplicaciones `.kit`, tooling Repo/Packman | No demuestra extensiones específicas completas de producto |
| Escena 3D | `assets/scenes/nomoyra_grid_twin_v001.usda` | No demuestra un gemelo sincronizado ni un modelo validado |
| WebRTC client | React/TypeScript, `OVAppStreamer`, `StreamVideoElement`, SDK NVIDIA | No demuestra reconexión, recuperación ante pérdida de red ni operación de producción |
| Configuración de streaming | `VITE_OMNI_SIGNALING_SERVER` y perfil del stream mediante entorno | No valida todas las topologías de red ni despliegues |
| Contratos canónicos | JSON Schema Draft 2020-12 con nueve definiciones: Site, Asset, Device, Signal, MeasurementEvent, ModelManifest, CommandIntent, AuthorizedCommandEnvelope, CommandResult | No reemplaza validaciones runtime, autorización, integridad criptográfica ni límites físicos |
| Platform API | FastAPI con registros Site/Asset/Device/Signal, ingesta/consulta MeasurementEvent, separación de credenciales de runtime/migración y scripts de roles PostgreSQL | CI PostgreSQL 17 con 7 pruebas de seguridad; base local dedicada migrada hasta `0003_tenant_integrity_rls`; quedan pruebas locales del rol runtime y de los endpoints |
| CI | Workflows separados de WebRTC, contratos y Platform API | No sustituye commissioning de hardware ni pruebas integrales |

## 2. Pruebas automatizadas

Resultados observados en GitHub Actions para el commit `70041890d97fcf8fd10c99924c422267b626d376`:

- **WebRTC client:** `npm ci`, `npm test` (5 tests) y `npm run build`: correctos.
- **Canonical contracts:** validación de esquema y ejemplos, incluidas condiciones negativas: correcta.
- **Platform API:** 6 pruebas superadas sobre SQLite: flujo Site → Asset → Device → Signal → MeasurementEvent, lectura histórica, validación de unidad/procedencia, aislamiento entre tenants, denegación de rol, rechazo de token ausente y Alembic upgrade/downgrade de las migraciones.

En la prueba de API se presenta una advertencia de deprecación de Starlette TestClient/HTTPX; no falla la CI, pero debe resolverse al actualizar la estrategia de cliente de pruebas.

## 3. Validación local reportada por el propietario

- Node.js 24.22.2 y npm 11.19.1.
- `npm ci`: 198 paquetes instalados; 0 vulnerabilidades reportadas por npm.
- `npm test`: 5 pruebas superadas.
- `npm run build`: compilación Vite exitosa.
- El bundle JavaScript sigue siendo grande (~809 kB minificado, ~242 kB gzip); la advertencia de 500 kB permanece.
- `repo.bat build`: éxito local.
- `nomoyra.grid_twin_streaming.kit`: iniciado con `app ready` y `RTX ready`.
- Chrome mostró el viewport Kit; el propietario reportó interacción de cámara remota satisfactoria.

La prueba del propietario valida el caso local observado. No equivale a pruebas sistemáticas de desconexión, reconexión, pérdida de red, múltiples clientes ni despliegue remoto.

## 4. Estado del Platform API

Implementado en el primer vertical slice:

- Registro de Site, Asset, Device y Signal.
- Endpoints de creación/listado, consulta individual de Asset y health checks.
- Verificación de JWT RS256 con clave pública, issuer y audience configurables.
- Scoping por tenant y site en la capa API.
- Validación de entrada/salida contra los contratos canónicos.
- Migración Alembic inicial para las cuatro tablas.
- Referencias protegidas para configuración/credenciales de dispositivos; no se aceptan contraseñas o claves directamente como credenciales.

Pendiente antes de integrar con PostgreSQL real o desplegar:

- Aprovisionar una base y roles dedicados; inspeccionar primero la instancia existente.
- Ejecutar upgrade/downgrade de Alembic en una base de prueba vacía y probar actualización.
- Verificar constraints de integridad y aislamiento también en el nivel de base de datos.
- Ejecutar los scripts de aprovisionamiento contra la base de desarrollo dedicada y validar conexión real con PostgreSQL 17 usando los dos roles separados.
- PostgreSQL Row-Level Security, persistencia de audit events, integración real de IdP, rotación de claves, rate limits y revisión de seguridad.
- Prueba de carga, observabilidad, backups y recuperación.

Las pruebas actuales usan SQLite en memoria y no conectan ni modifican el PostgreSQL local del propietario.

## 5. Alcance exacto de la ingesta de mediciones

La API recibe eventos ya normalizados y autenticados, valida su correspondencia con tenant/site/asset/signal/device, unidad, tipo de valor, protocolo y política de procedencia, y registra timestamps separados junto con calidad y procedencia. Permite consultar por site, asset, signal y ventana temporal. Alembic tiene dos revisiones y las pruebas automatizadas ejercitan upgrade/downgrade sobre SQLite temporal. La tabla inicial no está particionada por tiempo; el diseño de particiones/retención queda sujeto a volumen real y política de conservación. No existe todavía polling Modbus/CAN, gateway Edge, store-and-forward ni commissioning de instrumentación.

## 6. Declarado o diseñado, pendiente de inspección/implementación

| Elemento | Estado de evidencia |
|---|---|
| Frontend principal de producto | Pendiente; el cliente WebRTC no es el frontend energético |
| Telemetría/ingesta Edge | No se han verificado drivers, mapas OEM, buffer ni commissioning |
| PostgreSQL real | Servicio local reportado; no se ha validado esquema/migración del API sobre él |
| MQTT/Mosquitto | Servicio local reportado; integración de plataforma pendiente |
| Modelo físico FV existente | Declarado; falta inspección de código, parámetros, interfaz y validación |
| Forecast AutoGluon-TimeSeries | Declarado/documentado; falta auditoría de artefacto, datos, reproducibilidad, API y despliegue |
| Gemelos PCS/BESS/Load/System Energy | Arquitectura especificada; modelos y servicios pendientes |
| Hardware M&A | Requisitos pendientes; no existe SKU/BOM aprobados |
| PCS/BESS/BMS | Sin selección aprobada en la revisión |
| Control supervisado Option B | Decisión arquitectónica; no implementación física verificada |
| HIL/FAT/SAT | Evidencia de pruebas pendiente |

## 7. Condición para declarar una capacidad implementada

Una capacidad sólo pasa a IMPLEMENTED cuando hay código versionado, configuración reproducible, pruebas automatizadas pertinentes, evidencia de ejecución y contrato de interfaz documentado. Las capacidades que interactúan con hardware requieren además manual/mapa OEM aplicable, pruebas de commissioning y V&V del sistema.

Los diagramas, archivos de configuración, carpetas, modelos CAD y especificaciones no acreditan por sí solos una función ejecutable.


## 8. PostgreSQL tenant isolation (feature branch)

- Migration `0003_tenant_integrity_rls` enables RLS for Site, Asset, Device, Signal and MeasurementEvent on PostgreSQL.
- The API derives `tenant_id` only from the verified RS256 principal and sets it as a transaction-local GUC. SQLAlchemy reapplies the setting after every transaction begins; commit/rollback clears it automatically.
- Composite tenant/site foreign keys prevent cross-tenant and cross-site references between parent and child records.
- `nomoyra_app` is separate from the non-login owner and migrator; it has no DDL or BYPASSRLS privilege.
- GitHub Actions provisions a disposable PostgreSQL 17 database to validate migrations, RLS, referential integrity and runtime DDL denial.
- Developer-local PostgreSQL (2026-11-29): roles `nomoyra_owner`, `nomoyra_migrator`, `nomoyra_app` and dedicated `nomoyra_grid_twin_dev` were provisioned and verified in prior local inspection. Alembic successfully applied `0001_registry`, `0002_measurements`, and `0003_tenant_integrity_rls` using the configured migration URL. `alembic_version` reports `0003_tenant_integrity_rls`. `pg_tables` confirms `rowsecurity=true` for `sites`, `assets`, `devices`, `signals`, and `measurement_events`; `pg_policies` confirms the matching five `FOR ALL` tenant policies. The original `nomoyra_grid_twin` database was not modified. Pending: verify runtime login/privileges and local RLS fail-closed behavior under `nomoyra_app`, run the API test suite against this configuration, and perform local HTTP health checks.


### Evidencia CI — commit `d4ad24360bc953e44d66dbd6cd7086eec969531f`

- Platform API CI: PostgreSQL 17 efímero provisionado con roles separados; Alembic aplicó `0003_tenant_integrity_rls` con el rol migrator; suite completa: **7 passed**.
- Las pruebas verificaron lectura aislada por tenant, re-aplicación del contexto de tenant en sesiones API, rechazo de una relación Asset→Site entre tenants y denegación de DDL al rol runtime `nomoyra_app`.
- Los mensajes de error de PostgreSQL observados durante la prueba negativa corresponden a las violaciones esperadas de FK y permisos; el job terminó en éxito.
- Canonical Contracts CI: éxito.
- Omniverse Streaming Client CI: pruebas unitarias y build de producción exitosos.
- Alcance de esta evidencia: CI sobre un servicio PostgreSQL descartable. No acredita migración, RLS ni configuración de roles en el equipo local del propietario.
