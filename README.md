# Nomoyra Grid Twin

**Plataforma de gemelo digital energético, simulación y gestión supervisada de energía.**

Nomoyra Grid Twin integra activos energéticos físicos, adquisición de datos, modelos físicos y predictivos, escenarios, visualización 3D y supervisión de BESS/PCS. La arquitectura separa los datos operativos del canal de comandos y mantiene la autoridad de seguridad local en los controladores OEM.

> **Estado del repositorio:** desarrollo activo. Este repositorio contiene la base NVIDIA Omniverse Kit, una escena OpenUSD inicial y un cliente de streaming WebRTC integrado. La arquitectura objetivo está documentada; no debe interpretarse como prueba de que todos los servicios, gemelos, conexiones físicas o comandos estén implementados.

## Alcance del producto

- Inventario semántico de sites, activos, dispositivos y señales.
- Adquisición de telemetría con calidad, procedencia y trazabilidad temporal.
- Gemelos digitales de PV, PCS/inversor, BESS/batería, interfaz BMS, cargas, adquisición, control supervisado y sistema energético.
- Modelo físico FV existente y forecasting probabilístico como artefactos separados, sujetos a auditoría e integración.
- Balance energético, estimación, validación, escenarios y optimización.
- Control supervisado BESS/PCS con autorización, restricciones, interlocks, expiración, feedback y auditoría.
- Dos runtimes 3D: Omniverse Kit/OpenUSD para ingeniería y alta fidelidad; Babylon.js/GLB para visualización web ligera. WebRTC se reserva para streaming remoto de una sesión Kit.

## Principios arquitectónicos no negociables

1. **NMY-PA-001 está retirado.** No reutilizar su PCB, firmware, topología, aislamiento, microcontrolador ni selección de componentes. El nuevo bloque se denomina *Measurement & Acquisition Subsystem* y se define desde requisitos; aún no tiene SKU ni BOM aprobados.
2. **Control supervisado es una decisión arquitectónica, no una capacidad física ya habilitada.** La opción B requiere manual OEM, mapa de registros/protocolo, permisos, límites, interlocks, expiración, ACK, feedback y pruebas HIL/FAT/SAT.
3. Las protecciones locales del BMS y del controlador PCS permanecen bajo autoridad OEM. Nomoyra no las sustituye ni las puentea.
4. React, WebRTC y Omniverse no acceden directamente a actuadores. Las solicitudes pasan por API, Command Service y Edge Command Adapter autorizados.
5. Telemetría y comandos son planos separados. MQTT transporta eventos/telemetría; WebRTC transmite una sesión 3D; ninguno sustituye al otro.
6. El modelo físico FV y AutoGluon-TimeSeries se mantienen separados. No introducir `pvlib` ni reemplazar modelos existentes sin auditoría comparativa.
7. El perfil inicial off-grid y el perfil conectado a red son configuraciones distintas. No mezclar sus topologías ni ecuaciones.
8. Una escena CAD/USD estática es geometría L0, no un gemelo digital sincronizado por sí sola.

## Estado de implementación conocido

| Área | Evidencia en el repositorio | Estado |
|---|---|---|
| Omniverse Kit | Aplicaciones `.kit` y escena `.usda` inicial | Base presente; extensiones de producto por auditar |
| Streaming web | React + TypeScript + `@nvidia/ov-web-rtc` | Cliente integrado; prueba local Kit → Chrome e interacción de cámara reportada; reconexión y pérdida de red pendientes |
| Frontend de producto | `apps/platform-web`: consola React/TypeScript read-only, login OIDC Authorization Code + PKCE genérico, scopes de site, inventario y mediciones | Typecheck/build CI OK Windows + Ubuntu; configuración de IdP real y browser E2E pendientes |
| Backend y API | Platform API con registros Site/Asset/Device/Signal y eventos de medición normalizados; JWT RS256, SQLAlchemy, Alembic, PostgreSQL RLS y roles separados | Primer vertical slice; migración local `nomoyra_grid_twin_dev` hasta `0003_tenant_integrity_rls`; smoke test runtime local PASS; CI PostgreSQL valida aislamiento, DDL denial y suite de integración. IdP real y despliegue pendientes |
| Edge Acquisition | Simulación + ESP32-S3/DS18B20 por USB JSONL, outbox SQLite, MQTT 5/QoS 1 y consumidor tenant-scoped con JWT | CI Edge 24/24 Windows + Ubuntu; firmware ESP32-S3 compila en PlatformIO; adquisición física, driver eléctrico Modbus/CAN y commissioning pendientes |
| Twin Core / System Energy | Kernel de balance perfil-aware v0.1 con estados BALANCED/DEGRADED/IMBALANCED/INCOMPLETE; CI 9/9 en Windows y Ubuntu | Sin parámetros físicos hardcodeados; calibración y conexión a señales reales pendientes |
| Weather Ingestion | Adaptador Open-Meteo: GHI satelital como ESTIMATED y variables meteo NWP como FORECAST; CLI JSON snapshot separado de MeasurementEvent | CI 5/5 Windows + Ubuntu; consulta live por coordenadas de sitio y benchmark contra ERA5-Land/AutoGluon aún pendientes |
| Modelos FV/forecast | Declarados en documentación y manuscrito | Código/artefactos del modelo no están en el árbol actual de esta rama; auditoría/integración pendientes; no se reemplaza el baseline ERA5-Land/AutoGluon |
| Supervisión BESS/PCS | Decisión de arquitectura | Implementación física no verificada |
| Instrumentación | NMY-PA-001 retirado; nuevo M&A por requisitos | Diseño y selección pendientes |

## Estructura del repositorio

```text
NomoyraGridTwin/
├── source/                       # Aplicaciones y configuración NVIDIA Kit
├── assets/scenes/                # Escenas OpenUSD
├── apps/
│   ├── platform-web/             # Consola operativa de producto (read-only)
│   └── omniverse-streaming/      # Cliente React/WebRTC del runtime Kit
├── tools/                        # Toolchain Repo/Packman de Kit
├── templates/                    # Plantillas Kit
├── docs/
│   ├── architecture/             # Arquitectura, decisiones y contratos
│   ├── engineering/              # Roadmap, hardware y captura de datos
│   └── development/              # Guías de desarrollo
└── diagrams/architecture/        # Fuentes PlantUML vigentes
```

El frontend `apps/platform-web` ya contiene una primera consola de consulta para inventario, estado y telemetría, con soporte OIDC Authorization Code + PKCE genérico; aún requiere configuración del IdP real y validación local del propietario. Twin Core sólo dispone del kernel inicial de balance energético; PCS/BESS/Load, Command Service y despliegue reproducible siguen pendientes. Edge puede reenviar por MQTT a Platform API con un JWT real de gateway; hardware real y broker de producción siguen pendientes. `services/platform-api` y `packages/contracts` ya contienen el primer corte funcional y sus contratos, pero no representan la plataforma completa.

## Ejecutar la consola de producto

La consola principal de lectura es independiente de WebRTC/Omniverse. Desde la raíz:

```powershell
cd apps/platform-web
Copy-Item .env.example .env
npm install
npm run build
npm run dev
```

Abre `http://127.0.0.1:5173`. La API local en `APP_ENV=development` permite CORS sólo desde `localhost:5173` y `127.0.0.1:5173`. En otros entornos, define `CORS_ALLOWED_ORIGINS` con orígenes exactos, separados por comas; no uses `*` con bearer authentication.

La consola requiere un token RS256 válido emitido por el IdP. OIDC Authorization Code + PKCE genérico está implementado: configura authority, client_id y redirect URI en `.env`. El access token sólo vive en memoria; sessionStorage se usa únicamente para el estado temporal/code verifier del redirect. El modo manual es fallback de desarrollo cuando OIDC no está configurado. No introduzcas tokens, client secrets ni private keys en variables `VITE_*`.

## Ejecutar el cliente de streaming

Requisitos declarados por el módulo: Node.js 20 o superior, npm 10 o superior, Chromium y una aplicación Omniverse Kit configurada para streaming.

En PowerShell:

```powershell
cd apps/omniverse-streaming
Copy-Item .env.example .env
npm ci
npm test
npm run build
npm run dev
```

Antes de abrir el navegador, inicia la aplicación Kit configurada para streaming y comprueba que el servidor de señalización sea accesible desde el equipo donde se ejecuta el navegador.

Configura `VITE_OMNI_SIGNALING_SERVER` en el archivo `.env`. En desarrollo, el cliente usa `127.0.0.1` como valor local predeterminado. En compilación de producción, la dirección debe declararse explícitamente. Las variables `VITE_*` se incorporan al bundle del navegador: no guardes credenciales ni secretos en ellas.

## Documentación de arquitectura

- [Arquitectura objetivo y límites de implementación](docs/architecture/README.md)
- [Registro de decisiones arquitectónicas](docs/architecture/decision-register.md)
- [Perfiles físicos y niveles de madurez de gemelos](docs/architecture/system-profiles-and-digital-twins.md)
- [Contratos de datos canónicos](docs/architecture/data-contracts.md)
- [Requisitos del Measurement & Acquisition Subsystem](docs/architecture/measurement-acquisition-requirements.md)
- [Control supervisado BESS/PCS](docs/architecture/supervisory-control.md)
- [Estado de implementación y evidencia](docs/architecture/implementation-status.md)
- [Plan maestro de ejecución de ingeniería, software y hardware](docs/engineering/implementation-roadmap.md)
- [Hoja de captura de sitio, equipos y puntos de medición](docs/engineering/site-and-equipment-data-capture.md)
- [Desarrollo del cliente Omniverse Streaming](docs/development/omniverse-streaming.md)
- [Desarrollo del Edge Acquisition Runtime](docs/development/edge-runtime.md)
- [Estrategia de fuentes meteorológicas](docs/engineering/weather-data-source-strategy.md)
- [Firmware ESP32-S3 de adquisición](services/esp32-node/README.md)
- [Adaptador Open-Meteo](services/weather-ingestion/README.md)
- [Contrato de telemetría Edge/MQTT](docs/engineering/edge-telemetry-interface.md)
- [Twin Core — System Energy Balance](services/twin-core/README.md)
- [Inventario del subsistema electrónico embebido](docs/engineering/embedded-electronics-component-inventory.md)
- [Plan del nodo embebido e instrumentación](docs/engineering/embedded-node-and-instrumentation-plan.md)
- [Desarrollo de Platform Web](docs/development/platform-web.md)
- [Diagrama de contexto](diagrams/architecture/nomoyra-system-context.puml)
- [Diagrama de planos de datos y comandos](diagrams/architecture/nomoyra-data-and-command-planes.puml)

La referencia de arquitectura utilizada es **NG-ARCH-REV-001, revisión 0.1, 29-11-2026**. Es una arquitectura objetivo pendiente de revisión formal y de verificación integral del código, equipo OEM y sistema físico. No constituye liberación de compra, diseño eléctrico para construcción ni certificación.

## Licencias

La base Kit/Omniverse y el cliente WebRTC incorporan componentes y avisos de terceros. Revisa `LICENSE`, `PRODUCT_TERMS_OMNIVERSE`, `apps/omniverse-streaming/LICENSE.txt` y las licencias de dependencias antes de redistribuir o desplegar. No elimines avisos de copyright ni supongas que todo el repositorio comparte una única licencia.


## Product direction — Nomoyra Grid Shield

The selected application direction is **Nomoyra Grid Shield**: a predictive supervisory controller for continuity of prioritized loads in existing PV+BESS installations. It uses probabilistic PV forecasts and site telemetry to estimate energy deficits, calculate dynamic reserve and manage only approved secondary-load feeders. Native inverter, MPPT, BMS and protection functions retain authority; physical actuation remains gated by OEM evidence, authorization, interlocks and HIL/FAT/SAT.

The authoritative product decision, engineering scope, mathematical research question, simulation/SIL/HIL plan, safety requirements and next-session instructions are in [Nomoyra Grid Shield — Product Decision and Embedded-System Roadmap](docs/product/nomoyra-grid-shield-product-and-embedded-roadmap.md).

This is an approved development direction, not a claim of field validation or commercial proof. The immediate engineering path is to audit and reuse the existing Twin Core, Edge Runtime and contracts; define hardware/telemetry/forecast interfaces; implement the hardware-independent supervisory core; then validate through simulation, shadow operation and HIL before any physical actuation.


## NG-DEMO-165 electrical baseline and ESE selection source

The electrical reference configuration for the controlled NG-DEMO-165 bench is documented in [NG-DEMO-165 — Electrical Baseline and Energy Systems Engine Link](docs/engineering/ng-demo-165-electrical-baseline-and-ese-link.md).

The authoritative equipment-selection source is **Energy Systems Engine (ESE)**:
- Repository: https://github.com/ValentinoAlvarado/energy-systems-engine
- Reference branch: `feat/main`
- Deployed engineering application: https://energy-systems-engine.streamlit.app/
- NG-DEMO-165 selection baseline: `data/reference_cases/ng-demo-165/device_selection_baseline.json`

ESE currently marks the case `ENGINEERING_APPROVED_FOR_CONTROLLED_BENCH_TEST`. This is approval of the reference design for controlled bench testing, not proof that all devices are purchased, physically inspected, assembled, energized, commissioned or certified. The Twin documentation contains historical equipment variants that must be reconciled against the current ESE baseline; DC meter selection and other documented HOLDs remain blocked pending exact OEM evidence and engineering closure. See the linked electrical baseline for the exact scope, MPN schedule, discrepancy log and remaining release gates.
