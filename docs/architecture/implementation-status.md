# Estado de implementación y evidencia

**Corte documental:** 29-11-2026. Última verificación de CI: commit `dba4045bd9292a3e589a573e3493428be348976c`.  
Este registro separa lo observado en el repositorio, lo probado automáticamente, lo reportado en el equipo local y lo que sólo está diseñado o declarado.

## 1. Evidencia verificada en el repositorio

| Elemento | Evidencia | Lo que no demuestra |
|---|---|---|
| Base NVIDIA Kit | Aplicaciones `.kit`, tooling Repo/Packman | No demuestra extensiones específicas completas de producto |
| Escena 3D | `assets/scenes/nomoyra_grid_twin_v001.usda` | No demuestra un gemelo sincronizado ni un modelo validado |
| WebRTC client | React/TypeScript, `OVAppStreamer`, `StreamVideoElement`, SDK NVIDIA | No demuestra reconexión, recuperación ante pérdida de red ni operación de producción |
| Configuración de streaming | `VITE_OMNI_SIGNALING_SERVER` y perfil del stream mediante entorno | No valida todas las topologías de red ni despliegues |
| Contratos canónicos | JSON Schema Draft 2020-12 con nueve definiciones: Site, Asset, Device, Signal, MeasurementEvent, ModelManifest, CommandIntent, AuthorizedCommandEnvelope, CommandResult | No reemplaza validaciones runtime, autorización, integridad criptográfica ni límites físicos |
| Platform API | FastAPI con registro/ingesta, JWT RS256, tenant RLS, idempotencia de eventos y CORS con allowlist validada | CI PostgreSQL 17: **14 passed**; verificación runtime DB y Uvicorn/health local PASS; IdP real y browser E2E pendientes 
| Platform Web | Consola React/TypeScript de consulta para sites, assets, devices, signals, mediciones y health; token sólo en memoria; CORS API de sólo lectura | Typecheck/build CI OK Windows + Ubuntu; integración OIDC y validación browser/local con IdP real pendientes |
| CI | Workflows separados de WebRTC, contratos y Platform API | No sustituye commissioning de hardware ni pruebas integrales |

## 2. Pruebas automatizadas

Resultados observados en GitHub Actions, 29-11-2026:

- **WebRTC client:** `npm ci`, `npm test` (5 tests) y `npm run build`: correctos.
- **Canonical contracts:** validación de esquema y ejemplos, incluidas condiciones negativas: correcta.
- **Platform API:** **14 passed in 1.12s** en run `46250004771`, commit `d412ab7`. CI ejecutó smoke test PostgreSQL 17, RLS, tenant scope, event_id idempotency, readiness fail-closed, CORS permitido/rechazado, rechazo del wildcard y orígenes malformados.
- **Platform Web:** typecheck y build de producción correctos en Windows y Ubuntu, run `46249930592` (commit `3439ab5`), que incorpora OIDC Authorization Code + PKCE genérico con access token en memoria.
- **Edge Runtime:** **18 passed in 0.88s en Ubuntu** y **18 passed in 3.98s en Windows** en run `46248890752`, mismo commit.
- **Edge Runtime CI:** run `46247936868`, commit `0ec79a3`, finalizó correctamente: **10 passed in 0.26s en Ubuntu** y **10 passed in 0.54s en Windows**. La instalación de dependencias incluyó paho-mqtt 2.2.0.

La advertencia de compatibilidad/deprecación del cliente de pruebas debe seguir vigilándose al actualizar FastAPI/Starlette/HTTPX.

## 3. Validación local reportada por el propietario

- Windows local: Platform API Uvicorn inició correctamente. `GET /health/live` y `GET /health/ready` devolvieron 200; `GET /v1/sites` sin bearer token devolvió 401. Las solicitudes a `/` y `/favicon.ico` devolvieron 404 porque no existe ruta web raíz/favicon en este servicio API.
- La última ejecución local de API tests reportada por el propietario: **8 passed, 1 skipped** antes de los cambios posteriores de idempotencia y CORS; el test omitido requiere activar `NOMOYRA_POSTGRES_INTEGRATION=1` y se cubre en CI PostgreSQL. La última revisión de API debe repetirse localmente.
- `pip check`: sin dependencias rotas; PyTorch 2.9.0+cu128 y CUDA disponible en RTX 4060 Laptop GPU.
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

Pendiente antes de despliegue/producción:

- Repetir después de cada cambio la prueba local `services/platform-api/scripts/verify_local_postgres.py` con `nomoyra_app` y la suite local `python -m pytest services/platform-api/tests -q`; la última ejecución local reportada fue **6 passed, 1 skipped** antes de añadir los dos nuevos health tests. La nueva revisión requiere repetirla.
- Completar integración del proveedor de identidad (IdP), obtener clave pública RS256, issuer y audience reales; validar tokens de extremo a extremo.
- Añadir persistencia de audit events, rotación de claves, rate limits y revisión formal de seguridad.
- Añadir pruebas de carga, observabilidad, backups y recuperación.

La base de desarrollo local sí se migró y el smoke test de permisos/RLS pasó en Windows. Aún no se ha demostrado localmente el arranque HTTP con `nomoyra_app`, los endpoints health sobre PostgreSQL y el flujo completo de autorización mediante un IdP real. La CI PostgreSQL y la verificación local cubren ámbitos distintos.

## 5. Platform Web — primera consola de producto

- Aplicación independiente en `apps/platform-web`; no reutiliza el cliente de streaming Omniverse.
- Navegación de resumen, activos, dispositivos, señales e histórico de mediciones; incluye estado de API/DB y contexto Site.
- Sólo invoca endpoints GET. No contiene POST, setpoints, mandos PCS/BESS ni ruta de actuación.
- El bearer token se mantiene en memoria React y se elimina al desconectar o recargar; no se guarda en localStorage, sessionStorage, cookies ni variables VITE.
- OIDC Authorization Code + PKCE genérico implementado con `oidc-client-ts` 3.5.0. El issuer/authority, client ID y redirect URI son configuración local; selección/registro del IdP y prueba browser E2E están pendientes.
- Platform API restringe CORS: en desarrollo permite `localhost:5173` y `127.0.0.1:5173`; otros entornos requieren allowlist explícita. Métodos GET/OPTIONS, headers Authorization/Content-Type y sin credenciales CORS.
- CI Platform Web run `46249930592`: typecheck/build correctos en Windows y Ubuntu tras integrar `oidc-client-ts` 3.5.0. Falta registro/configuración del proveedor y browser E2E con usuario/tenant reales.

## 6. Edge Acquisition Runtime — revisión 0.1

- Código en `services/edge-runtime/`: perfil sintético, generador determinista, fábrica MeasurementEvent con validación JSON Schema canónica, SQLite outbox, backoff y publisher MQTT 5/QoS 1.
- El perfil de demostración está marcado `simulation_only=true`; IDs ficticios y procedencia SIMULATED, no mediciones ni límites reales.
- Broker local opcional en `infra/mqtt/compose.yaml`, anónimo/plaintext y loopback-only; no reutilizar fuera de desarrollo.
- Brokers no locales requieren CA TLS verificada; credenciales y certificados se configuran externamente.
- Consumidor MQTT→Platform API implementado: valida tenant/topic/payload, usa JWT gateway, manual ACK, sesión persistente y cuarentena durable.
- No existe polling Modbus/CAN, gateway físico, register map OEM, calibración ni commissioning.

## 7. Alcance exacto de la ingesta de mediciones

La API recibe eventos ya normalizados y autenticados, valida su correspondencia con tenant/site/asset/signal/device, unidad, tipo de valor, protocolo y política de procedencia, y registra timestamps separados junto con calidad y procedencia. Permite consultar por site, asset, signal y ventana temporal. Alembic tiene tres revisiones (`0001_registry`, `0002_measurements`, `0003_tenant_integrity_rls`); CI valida migraciones PostgreSQL y las pruebas funcionales ejercitan upgrade/downgrade sobre SQLite temporal. La tabla inicial no está particionada por tiempo; el diseño de particiones/retención queda sujeto a volumen real y política de conservación. El scaffold Edge genera muestras SIMULATED y conserva el outbox local con reintento. El consumidor MQTT→API está implementado; todavía no hay polling Modbus/CAN, gateway físico, calibración ni commissioning.

## 8. Declarado o diseñado, pendiente de inspección/implementación

| Elemento | Estado de evidencia |
|---|---|
| Frontend de producto | Consola de lectura `apps/platform-web` implementada; CI typecheck/build aprobada. IdP/OIDC y browser E2E pendientes |
| Edge Acquisition Runtime | Simulación, outbox SQLite, publisher MQTT 5/QoS 1 y consumidor MQTT→Platform API autenticado; quarantine durable y manual ACK; Edge CI: **18 passed en Windows y 18 passed en Ubuntu** | Sin drivers Modbus/CAN ni commissioning físico; la prueba con IdP/tokens reales queda pendiente |
| Twin Core / System Energy | Kernel de balance por perfil off-grid/grid-connected con timestamps, freshness, skew, calidad, procedencia, residuo y estado de completitud | **9 passed en Windows y 9 passed en Ubuntu**; parámetros y señales proceden del caller; no es un modelo físico calibrado |
| PostgreSQL real | PostgreSQL 17 local; `nomoyra_grid_twin_dev` migrada hasta `0003_tenant_integrity_rls`; RLS/policies y smoke test de rol runtime verificados localmente |
| MQTT/Mosquitto | Cliente MQTT 5 y configuración Mosquitto local loopback versionados; CI valida outbox y política TLS; broker local aún no probado en el equipo del propietario |
| Modelo físico FV existente | Declarado; falta inspección de código, parámetros, interfaz y validación |
| Forecast AutoGluon-TimeSeries | Declarado/documentado; falta auditoría de artefacto, datos, reproducibilidad, API y despliegue |
| Gemelos PCS/BESS/Load/System Energy | Kernel System Energy balance v0.1 implementado; modelos físicos PCS/BESS/Load y modelo FV existente pendientes de auditoría/integración |
| Hardware M&A | Requisitos pendientes; no existe SKU/BOM aprobados |
| PCS/BESS/BMS | Sin selección aprobada en la revisión |
| Control supervisado Option B | Decisión arquitectónica; no implementación física verificada |
| HIL/FAT/SAT | Evidencia de pruebas pendiente |

## 9. Condición para declarar una capacidad implementada

Una capacidad sólo pasa a IMPLEMENTED cuando hay código versionado, configuración reproducible, pruebas automatizadas pertinentes, evidencia de ejecución y contrato de interfaz documentado. Las capacidades que interactúan con hardware requieren además manual/mapa OEM aplicable, pruebas de commissioning y V&V del sistema.

Los diagramas, archivos de configuración, carpetas, modelos CAD y especificaciones no acreditan por sí solos una función ejecutable.


## 10. PostgreSQL tenant isolation (feature branch)

- Migration `0003_tenant_integrity_rls` enables RLS for Site, Asset, Device, Signal and MeasurementEvent on PostgreSQL.
- The API derives `tenant_id` only from the verified RS256 principal and sets it as a transaction-local GUC. SQLAlchemy reapplies the setting after every transaction begins; commit/rollback clears it automatically.
- Composite tenant/site foreign keys prevent cross-tenant and cross-site references between parent and child records.
- `nomoyra_app` is separate from the non-login owner and migrator; it has no DDL or BYPASSRLS privilege.
- GitHub Actions provisions a disposable PostgreSQL 17 database to validate migrations, RLS, referential integrity and runtime DDL denial.
- Developer-local PostgreSQL (2026-11-29): roles `nomoyra_owner`, `nomoyra_migrator`, `nomoyra_app` and dedicated `nomoyra_grid_twin_dev` were provisioned and verified. Alembic successfully applied all three migrations; `alembic_version` reports `0003_tenant_integrity_rls`. RLS and all five tenant policies are active. Local `verify_local_postgres.py` passed all seven checks, including runtime role identity, effective grants, tenant A/B isolation, fail-closed behavior without context and DDL denial. Synthetic data was rolled back. The original `nomoyra_grid_twin` database was not modified. Pending: rerun the latest CORS/API tests locally and validate the Platform Web browser session with a real IdP-issued token.


### Evidencia CI — ejecución actualizada 29-11-2026

- Platform API CI: PostgreSQL 17 efímero provisionado con roles separados; Alembic aplicó `0003_tenant_integrity_rls` con el rol migrator; suite completa: **7 passed**.
- Platform API CI run `46245729025` validated the runtime smoke check and **7 passed**.
- Platform API CI run `46246404371` (commit `09dd3f7739d00fc236a1220c831289791c906ffe`): smoke check runtime con todos los checks **PASS**; suite completa **9 passed in 1.47s**, incluidos health live/ready y readiness failure sin filtrar detalles internos.
- Las pruebas verificaron lectura aislada por tenant, re-aplicación del contexto de tenant en sesiones API, rechazo de una relación Asset→Site entre tenants y denegación de DDL al rol runtime `nomoyra_app`.
- Los mensajes de error de PostgreSQL observados durante la prueba negativa corresponden a las violaciones esperadas de FK y permisos; el job terminó en éxito.
- Canonical Contracts CI: éxito.
- Omniverse Streaming Client CI: pruebas unitarias y build de producción exitosos.
- Alcance de esta evidencia: CI sobre un servicio PostgreSQL descartable. La evidencia local de migración/RLS y smoke test runtime está registrada por separado arriba; la CI no acredita el arranque HTTP local, la integración IdP ni pruebas físicas.


## 11. MQTT gateway → Platform API — evidencia CI 29-11-2026

- Commit `5d4398daf91550ed5c881055bc14c1d4d70e690e`.
- Platform API CI run `46248890871`: **9 passed in 1.07s**, con PostgreSQL 17 efímero, RLS smoke test, integridad y pruebas de idempotencia de eventos.
- Edge Runtime CI run `46248890752`: **18 passed in 0.88s (Ubuntu)** y **18 passed in 3.98s (Windows)**.
- La ruta MQTT consume mensajes QoS 1 con manual acknowledgement. Sólo ACK tras la aceptación de Platform API o después de persistir una entrada permanente en quarantine SQLite.
- Fallos 401/403, red, 408/425/429 y 5xx no se ACKean; el subscriber desconecta para que la sesión MQTT persistente permita redelivery.
- Gateway config debe incluir tenant UUID, API URL y un RS256 bearer token real con rol `telemetry_ingestor` y scopes explícitos. El gateway no tiene DATABASE_URL ni PostgreSQL login.
- El API aplica tenant desde principal JWT, verifica site/asset/device/signal, unidad, tipo, procedencia y protocolo; RLS sigue aplicando en PostgreSQL.
- Queda pendiente prueba local end-to-end con IdP real, un Site/Asset/Device/Signal registrados y broker con credenciales/TLS/ACL. El broker anónimo/plaintext actual es loopback de desarrollo y no autentica gateways.


## 12. Twin Core — System Energy Balance v0.1

- Servicio puro en `services/twin-core`; no depende de CUDA, FastAPI, broker ni equipo físico.
- Sign convention: supply = PV + BESS discharge + grid import; demand = load + BESS charge + grid export + system losses.
- Grid import/export sólo se permiten en `NG-GRID-CONNECTED-REF`; se rechazan dentro de `NG-OFFGRID-REF`.
- Todos los canales requeridos se entregan explícitamente; las pérdidas nunca se asumen cero. Faltantes, timestamps fuera de freshness/future-skew, skew temporal excesivo, calidad inválida o procedencia no admitida producen `INCOMPLETE`.
- Los estados `BALANCED`, `DEGRADED` e `IMBALANCED` distinguen el residual del estado/calidad de las fuentes. La tolerancia, freshness y skew son parámetros obligatorios del evaluador, no defaults universales.
- CI run `46249150038`: **9 passed in 0.02s en Windows y 9 passed in 0.04s en Ubuntu**.
- No constituye modelo PV/PCS/BESS calibrado, estimador SOC/SOH, optimizador, protección ni autorización de control. Las validaciones físicas quedan pendientes de señales reales y equipos.


## 13. Platform Web + CORS — evidencia CI

- Frontend read-only separado del viewer WebRTC, con consultas a sites/assets/devices/signals/measurements y health.
- CI run `46249443996`: typecheck/build de Platform Web completados correctamente en Windows y Ubuntu.
- Platform API CI run `46249488084`: **11 passed in 1.33s**, incluidos CORS local/external. Endurecimiento adicional que rechaza wildcard y URL origins malformados está en run posterior y pendiente de resultado al corte.
- En desarrollo, CORS permite sólo los dos orígenes locales explícitos; en staging/production se requiere `CORS_ALLOWED_ORIGINS` exacto. Métodos GET/OPTIONS, headers Authorization/Content-Type, `allow_credentials=false`.
- No se ha validado el login con un IdP real. La consola admite OIDC genérico pero no está configurada con authority/client ID/redirect reales; el bearer sólo vive en memoria y una recarga requiere autenticar de nuevo. `sessionStorage` conserva únicamente estado transitorio y PKCE verifier durante el redirect. Entrada manual disponible sólo cuando OIDC no está configurado.


## 14. Embedded Acquisition + Weather Ingestion — baseline físico/digital

- **ESP32-S3:** firmware de telemetría sin control de actuadores; compilación PlatformIO ESP32-S3 CI aprobada en run `46282535159`, commit `69ec70e`.
- **Sensor físico único:** DS18B20 en backsheet del CSUN165-36M, 1-Wire, GPIO4, muestreo 10 s, USB CDC JSONL a 115200 baud. No mide temperatura de aire ni irradiancia.
- **Edge serial:** valida el frame, asigna timestamps en host (la placa no inventa reloj), produce `MeasurementEvent` `ONEWIRE/MEASURED`, usa ID determinista para deduplicación y lo persiste en SQLite antes de publicar.
- **Edge Runtime CI:** run `46282535285`, commit `69ec70e`: **24 passed en Ubuntu y 24 passed en Windows**.
- **Weather Ingestion:** Open-Meteo Satellite Radiation GHI se mantiene como dataset externo `ESTIMATED`; temperatura 2 m/RH2m/nubes/viento proceden de NWP y se etiquetan `FORECAST`. No se envían por MQTT como MeasurementEvent.
- **Weather CI:** run `46286846490`, commit `dba4045`: **7 passed en Ubuntu y 7 passed en Windows**. Incluye forecast-only seguro por defecto y verificación de opt-in explícito --include-satellite. La suite usa transporte simulado; no implica consulta real de las coordenadas del sitio.
- **Open-Meteo comercial/licencia:** Satellite Radiation API sólo está disponible en Professional/Enterprise; Standard no la incluye. Professional anuncia presupuesto de 5M llamadas/mes, pero la página no publica precio monetario. Forecast no comercial dispone del tier gratuito con límite de 10.000 llamadas/día y 300.000/mes. No invocar --include-satellite hasta autorizar el producto de pago. Atribución CC BY 4.0.
- **Decisión de instrumentación:** diferir SHT31/estación ambiente, humedad, viento y piranómetro. Mantener DS18B20 opcional para calibrar temperatura posterior del módulo. La fuente satelital no sustituye Vdc/Idc/Pdc/Wh medidos.
- **Limitación de integración:** el adaptador meteorológico produce JSON snapshots; todavía no existe persistencia de weather feature store ni conexión al forecast model. En el árbol de esta rama no aparece el código/artefacto AutoGluon; no se ha reemplazado el baseline ERA5-Land del manuscrito.
- **Estado global CI a este corte (commit dba4045):** Platform API 15 passed (run 46286846478); Edge 24 Windows + 24 Ubuntu (46286846475); Weather 7 Windows + 7 Ubuntu (46286846490); Twin Core 9 Windows + 9 Ubuntu (46286846469); Platform Web build Windows + Ubuntu (46286846436); ESP32 PlatformIO compile (46286846424); Contracts (46286846428) y WebRTC (46286846491) pass.
- **Falta validación física:** no se ha conectado una placa/sensor real, no se ha medido salida eléctrica PV, no se ha calibrado DS18B20 con referencia ni ejecutado commissioning.

## 15. Decisión de compra por etapas — NG-ENG-EMB-001

- **Etapa 1 inmediata:** ESP32-S3 DevKitC-1 N16R8, DS18B20 impermeable, pull-up 4.7 kΩ, protoboard 400 puntos y 40 jumpers macho-hembra. Precio de referencia observado: **S/68.10** antes de envío; cable USB-C de datos añade S/10 sólo si no se tiene uno. Ver el documento docs/engineering/embedded-node-and-instrumentation-plan.md.
- **Meteorología local:** SHT31, humedad, viento, piranómetro y estación ambiental quedan aplazados. Open-Meteo Forecast puede cubrir covariables NWP en evaluación no comercial; GHI satelital requiere Professional/Enterprise.
- **Etapa 2:** medidor DC PZEM-017 con shunt como candidato de preselección (listado local S/110 con shunt 100 A). No aprobado: confirmar rango/shunt, topología, punto de medida, alimentación auxiliar y aislamiento RS485 antes de compra o conexión. La referencia 100 A puede estar sobredimensionada para el panel de 165 W.
- **No comprar en este corte:** batería/BESS, PCS/inversor, MPPT, PLC, relés/contactor, driver de potencia ni enclosure final. Su selección depende de perfil físico, cargas, unifilar, MPS y documentación OEM.
- **Estado de la placa:** firmware compila; no hay evidencia de que el propietario haya adquirido/flasheado la placa ni conectado/calibrado la sonda.

## 10. NVIDIA Omniverse Kit Base Editor — prueba local del propietario (2026-11-29)

El propietario ejecutó el launcher existente C:\OmniKit\omni.app.editor.base.bat. La instalación reporta VERSION 110.4.1-rc.1+production.7547.c3ee93d4.gl. El log local muestra:
- omni.app.editor.base-110.4.1 startup;
- app ready;
- RTX ready;
- Driver 616.56 y D3D12;
- NVIDIA GeForce RTX 4060 Laptop activa;
- extensiones USD/Hydra/RTX y PhysX 110.4.1 cargadas;
- hardware/OS: Intel Core i7-14700HX, Windows 11 Pro 26H2, 16091 MB RAM total y 2225 MB RAM libre durante el arranque.

Advertencias del log:
- Intel UHD Graphics se omite como GPU RTX no compatible; RTX 4060 aparece activa.
- Se emite warning de posible incompatibilidad de versión carb::ujitso IFactory v0.3 frente a v0.2, pero el editor alcanza app ready y RTX ready. Investigar sólo si causa fallos reproducibles de extensiones, USD, import/export o ejecución; registrar logs adicionales.

**Límite:** esta evidencia prueba el arranque del Kit Base Editor y RTX, no prueba que NG-DEMO-165 USD ya se haya abierto, guardado o validado. El siguiente paso es cargar el archivo assets/digital-twin/ng-demo-165/ng_demo_165_blockout_v001.usda y comprobar Stage/viewport/units/axis/prim metadata; guardar nuevas revisiones sin sobrescribir v001.

Recursos en el momento del arranque: C: dispone de 187.375 GB libres; la RAM libre observada tras iniciar Kit era 2225 MB. Trabajar con mallas y texturas moderadas, limitar procesos paralelos y medir recursos durante importación y simulación.
