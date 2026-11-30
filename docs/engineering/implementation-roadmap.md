# Plan maestro de ejecución de ingeniería — Nomoyra Grid Twin

**Documento:** NG-ENG-PLAN-001  
**Revisión:** 0.1  
**Corte:** 29-11-2026  
**Estado:** plan de trabajo propuesto para ejecución; no es aprobación de diseño eléctrico, compra, construcción ni puesta en servicio.

## 1. Objetivo de cierre

Completar Nomoyra Grid Twin como una plataforma energética verificable que conecte, con trazabilidad:

1. Sistema físico: generación FV, conversión, almacenamiento, cargas, distribución y protecciones.
2. Measurement & Acquisition: instrumentos, transductores, DAQ, calibración, sincronización y diagnóstico.
3. Edge Acquisition Runtime: drivers documentados, normalización, calidad, buffer y transporte seguro.
4. Data Platform: identidad, activos, telemetría, persistencia, auditoría y APIs.
5. Twin Core / EMS: modelos físicos y predictivos, estimación, balance, escenarios y optimización.
6. Supervisory Control: autorización, restricciones, ciclo de vida de comandos, adaptador Edge y feedback.
7. Product Experience: interfaz operativa principal y visualización web/3D.
8. Engineering Workbench: CAD, simulación, esquemas, documentación y trazabilidad.
9. Verification & Validation: MiL, SiL, HIL, FAT, SAT, ciberseguridad y operación.

La condición de cierre no es que las carpetas existan. Cada capacidad debe tener código o artefacto ejecutable, configuración reproducible, interfaz versionada, pruebas pertinentes y evidencia de validación.

## 2. Baseline verificado al corte

### 2.1 Software y repositorio

- Rama de trabajo: `feature/architecture-baseline-v0.2`; PR #1 permanece abierto y en borrador hacia `main`.
- `main` no se modifica como parte de este plan.
- La base Kit/Omniverse y la escena OpenUSD inicial existen.
- El cliente React/TypeScript WebRTC conecta con una sesión Kit; su alcance es streaming remoto, no la UI energética principal. `apps/platform-web` ya ofrece consola React read-only para inventario/mediciones; CI typecheck/build Windows + Ubuntu correctos. IdP/OIDC y browser E2E pendientes.
- `packages/contracts` contiene contratos JSON Schema.
- `services/platform-api` contiene el primer vertical slice FastAPI de Site, Asset, Device, Signal y MeasurementEvent.
- PostgreSQL 17 local: la base dedicada `nomoyra_grid_twin_dev` migró hasta `0003_tenant_integrity_rls`; cinco tablas de dominio tienen RLS y sus políticas tenant. CI API run `46250004771` pasó 14 pruebas, incluidos RLS, idempotencia y rechazo de wildcard/orígenes CORS malformados.
- El smoke test del rol runtime pasó localmente: identidad `nomoyra_app`, DML permitido, DDL/DELETE/BYPASSRLS/ownership no permitidos, aislamiento de tenants y fail-closed sin contexto.
- CI PostgreSQL 17 ha validado el smoke test y la suite de seguridad; la ejecución Platform API CI `46246404371` terminó con **9 passed**.
- El propietario verificó en Windows Uvicorn: `/health/live`=200, `/health/ready`=200 y `/v1/sites` sin token=401. Suite local de una revisión anterior: **8 passed, 1 skipped**; pendiente repetir contra el último commit con idempotencia/CORS. `pip check` limpio y CUDA disponible en RTX 4060.
- Edge tiene simulador, outbox SQLite, MQTT 5/QoS 1, consumidor con JWT, quarantine/manual ACK y primer serial driver DS18B20 ESP32-S3. CI serial/Edge: 24 pruebas por SO; firmware PlatformIO compila.
- Weather Ingestion tiene adaptador Open-Meteo separado: GHI satelital ESTIMATED y weather NWP FORECAST; CI actual 7 pruebas por SO, incluido forecast-only por defecto y opt-in satelital. No está todavía conectado a persistencia de covariables ni al forecasting.
- Entorno local compartido: `.venv`, Python 3.13.2, PyTorch 2.9.0+cu128, torchvision 0.24.0+cu128; CUDA disponible en NVIDIA GeForce RTX 4060 Laptop GPU. No crear otro venv ni sustituir el runtime CUDA sin revisión.

### 2.2 Sistema físico y hardware

- El único módulo FV declarado en posesión es CSUN165-36M, 165 W.
- No hay PCS/inversor, batería/BMS, topología, cargas, protecciones, gateway ni referencias de medición aprobadas en el baseline actual.
- El subsistema NMY-PA-001 está retirado. No reutilizar su PCB, microcontrolador, firmware, topología, aislamiento ni BOM.
- El nuevo Measurement & Acquisition Subsystem es requisito-primero. No hay BOM ni SKU aprobados.
- Se conserva la separación entre perfil off-grid y grid-connected; la discrepancia documental debe cerrarse antes de dimensionar.

## 3. Límites no negociables

1. No comprar ni congelar BOM antes de aprobar configuración física, topología, lista de cargas y Measurement Point Schedule.
2. No inventar tensión/corriente de batería, potencia de PCS, rango MPPT, calibre de conductor, fusible, categoría de medición, aislamiento o clearance.
3. No usar un único rango/frecuencia/clase de precisión para todos los canales. El requisito se define por punto y por fenómeno.
4. BMS y controlador OEM de PCS conservan protecciones y límites locales. Nomoyra no los sustituye ni los puentea.
5. UI, React, WebRTC, Omniverse, USD y Grafana nunca escriben directamente en actuadores.
6. Data plane y command plane permanecen separados. Telemetría no es canal de comandos.
7. NMY-PA-001 permanece retirado. No añadir `pvlib` ni reemplazar el modelo FV o AutoGluon-TimeSeries existentes sin auditoría comparativa.
8. No habilitar comandos físicos sin manual OEM, mapa/version, límites, interlocks, expiración, secuencia, ACK, feedback, fallback y HIL/FAT/SAT.
9. El PLC es opcional y sólo se introduce si un requisito probado de E/S determinista, secuencias o enclavamientos externos no está cubierto por el controlador OEM.
10. No declarar SCADA certificado, seguridad funcional, producto comercial o commissioning a partir de pruebas software.

## 4. Workstreams y gates de entrega

| Gate | Paquete | Entregables obligatorios | Criterio de salida |
|---|---|---|---|
| G0 | Configuración y perfil físico | System Configuration Record; decisión documentada NG-DEMO-165/off-grid/grid-connected; alcance del demostrador | Perfil, límites de alcance y topología de referencia aprobados |
| G1 | Ingeniería eléctrica y sitio | levantamiento del sitio; diagrama unifilar; lista de cargas; fuentes AC/DC; puesta a tierra; protecciones; condiciones ambientales | SLD revisado; hipótesis y cálculos trazables; riesgos eléctricos identificados |
| G2 | Equipos y compatibilidad OEM | datasheets y manuales de módulo, MPPT/PCS/inversor, batería, BMS, medidores y cargas; firmware; interfaces; garantías | ratings compatibles y mapa OEM documentado; no quedan interfaces críticas supuestas |
| G3 | Measurement & Acquisition | Measurement Point Schedule; presupuesto de incertidumbre; requisitos de aislamiento/EMC; calibración; sincronización; protocolo y mapas | cada punto tiene rango, precisión, resolución, frecuencia, signo, unidad, interfaz y requisito de seguridad |
| G4 | Diseño detallado y BOM | selección de instrumentos/DAQ/gateway; esquemas; protecciones; cableado; enclosure; térmica; segregación; lista de materiales/costeo | revisión de diseño aprobada; BOM controlada con datasheets y criterios de sustitución |
| G5 | Edge Acquisition Runtime | adaptadores por equipo/protocolo autorizado; registro de mapa versionado; escalado; timestamp; calidad; secuencia; buffer; watchdog; MQTT TLS/ACL | pruebas con simulador o equipo real; pérdida WAN y recuperación; sin datos GOOD falsos |
| G6 | Twin Core y modelos | auditoría de modelo FV existente y artefactos AutoGluon; modelos PCS/BESS/Load/M&A/System; APIs de modelos; manifiestos y parameter sets | reproducibilidad, dominio de validez, incertidumbre y residuales verificados contra datos independientes |
| G7 | Product Experience y 3D | frontend principal; RBAC; alarmas/estados; tendencias; configuración; vista Babylon/GLB; asociación de `asset_id`; Kit/OpenUSD de ingeniería | UI operativa conectada a API/stream; calidad y procedencia visibles; ningún camino UI→actuador |
| G8 | Supervisory Control | Command Service; Command Intent/Authorized Envelope/Result; RBAC; aprobación; constraint validator; expiración; secuencia; idempotencia; auditoría; Edge adapter | modo READ_ONLY/SHADOW antes de cualquier ejecución; pruebas negativas y revisión de seguridad |
| G9 | V&V y commissioning | MiL/SiL/HIL; FAT/SAT; calibración; inyección de fallos; pérdida de comunicación; protección; evidencias | protocolos firmados, desviaciones cerradas y autorización formal del sitio |
| G10 | Operación y soporte | observabilidad; backups/restore; actualización firmada; gestión de secretos; rotación; inventario; mantenimiento; ciberseguridad | procedimientos reproducibles, responsables, runbooks y recuperación probada |

Gates secuenciales no significan que todo el software deba esperar. Los contratos, el scaffolding y las pruebas sintéticas pueden desarrollarse en paralelo, pero ningún diseño físico dependiente de datos faltantes pasa a liberación.

## 5. Ruta de ejecución priorizada

### Sprint A — cerrar plataforma local (software)

**Evidencia:** Uvicorn local, health live/ready 200, bearer ausente 401, PostgreSQL runtime smoke PASS; CI Platform API más reciente 11 passed e incluye CORS. La suite local debe repetirse tras CORS/idempotencia. Pendientes de Sprint A: authority/client registration/redirect del IdP real y prueba de browser, auditoría persistente, observabilidad/backups y endurecimiento de producción.

1. Cerrar comportamiento de `/health/live` y `/health/ready`; readiness debe responder 503 sin filtrar detalles cuando PostgreSQL no responde.
2. Ejecutar suite local, CI y verificación runtime PostgreSQL.
3. Ejecutar Uvicorn contra la base dedicada y comprobar ambos health endpoints.
4. Añadir observabilidad mínima, settings validados, logs estructurados y pruebas de configuración.
5. Resolver integración de identidad real: issuer, audience y clave pública RS256; no usar tokens inventados.

**Salida:** Platform API ejecutable en Windows con DB local y controles de seguridad; sin declarar todavía integración OEM.

### Sprint B — contratos y Data Platform

**Base añadida:** contrato MQTT/Edge, topic por tenant/site/asset/signal, publisher QoS 1, outbox local y consumidor MQTT→Platform API autenticado con JWT de gateway, manual ACK, sesión persistente, quarantine y retry-on-transient. API idempotente por event_id. CI aprobada (Platform API 11 tests; Edge 18 tests en cada SO). Queda ejecutar con IdP real, broker con TLS/ACL y entidades registradas.

1. Fijar envelope canónico de telemetría y reglas de calidad/procedencia.
2. Incorporar broker MQTT 5/TLS y ACL, sin mezclar WebRTC.
3. Implementar ingesta asíncrona, validación, idempotencia/deduplicación y DLQ.
4. Definir retención, particionamiento, índices y estrategia de archivado a partir de tasa real de eventos.
5. Añadir auditoría y métricas de ingestión/latencia/pérdida.

**Salida:** evento sintético → Edge outbox → MQTT → subscriber autenticado → Platform API/RLS → PostgreSQL → API, con trazabilidad. La CI verifica componentes y contratos; el end-to-end local con IdP real sigue siendo una validación pendiente.

### Sprint C — Edge Acquisition

**Base física incorporada:** ESP32-S3 + DS18B20 trasero de módulo FV, USB JSONL a Edge, persistencia SQLite, deduplicación y transporte MQTT/API. No contiene control de potencia ni drivers eléctricos. El siguiente equipo debe medir Vdc/Idc/Pdc/Wh mediante instrumento DC adecuado y una interfaz aislada/documentada, tras cerrar MPS y revisión eléctrica.

**Clima digital:** Open-Meteo Forecast puede ejecutarse en modo gratuito no comercial; el CLI opera Forecast-only por defecto y requiere --include-satellite para pedir GHI de pago. GHI satelital requiere Professional/Enterprise y cotización, por lo que no es gasto obligatorio de Etapa 1. La estación meteorológica local se difiere. GHI no sustituye Vdc/Idc/Pdc/Wh ni DS18B20 de backsheet.

**Base añadida:** fuente de temperatura sintética, normalizador MeasurementEvent v1.0, calidad BAD fuera de rango, persistencia SQLite y retry/backoff. Todo el perfil de ejemplo está marcado simulation-only y usa IDs ficticios.

1. Implementar primero interfaces/adaptadores simulados con contratos.
2. Añadir registro de dispositivos, mapa de señales y configuración versionada.
3. Integrar Modbus RTU/TCP o CAN únicamente después de recibir modelo/firmware/manual OEM.
4. Implementar timestamp, secuencia, calidad, watchdog, reconexión y buffer store-and-forward.
5. Probar con hardware-in-the-loop cuando existan equipos y adaptadores físicamente compatibles.

**Salida:** adquisición demostrable, pérdida de enlace controlada y recuperación sin falsificar datos.

### Sprint D — gemelos/modelos

**Weather Ingestion:** Open-Meteo GHI satelital y variables NWP están disponibles como snapshots separados; el CLI ya es Forecast-only por defecto; --include-satellite habilita Satellite Radiation con acceso licenciado. GHI requiere Professional/Enterprise (precio por cotización). La integración al modelo probabilístico sigue pendiente de benchmark leakage-safe con ERA5-Land como baseline. No reemplazar AutoGluon ni el modelo FV existente por este adaptador.

**Base añadida:** `services/twin-core` contiene System Energy Balance v0.1, con perfiles separados, freshness, timestamp skew, procedencia/calidad, incertidumbre y estados incomplete/degraded/imbalanced. CI pasa 9/9 en Windows y Ubuntu. No reemplaza modelo FV ni implementa todavía PCS/BESS/Load.

1. Localizar e inspeccionar el código ejecutable del modelo FV declarado; no basta el manuscrito.
2. Auditar el artefacto AutoGluon-TimeSeries, dataset, covariables, horizonte, splits temporales, reproducibilidad y API.
3. Preservar ambos sistemas como artefactos separados; comparar salidas con mediciones.
4. Implementar modelos PCS/BESS/Load/M&A basados en datasheets, manuales y ensayos.
5. Extender el kernel System Energy Balance ya implementado con señales registradas, parámetros de sitio, incertidumbre metrológica y evidencia independiente.
6. Probar co-simulación y FMI/FMU sólo cuando modelo, solver, timestep, licencia y necesidad estén definidos.

**Salida:** cada gemelo posee contrato, modelo, parámetros/versionado, dominio de validez, evidencia y residuales.

### Sprint E — frontend y visualización

**Base añadida:** `apps/platform-web` contiene consola read-only para health, sites, activos, dispositivos, señales e histórico. OIDC Authorization Code + PKCE genérico implementado con token en memoria (`oidc-client-ts` 3.5.0); sólo el estado temporal PKCE vive en sessionStorage durante redirect. Typecheck/build CI correctos en Windows/Ubuntu. Configuración del IdP real y browser E2E pendientes.

1. Ampliar la UI principal ya creada con tendencias, alarmas, filtros, exportaciones y visualización de balances, separada de la aplicación WebRTC.
2. Implementar inventario, estado/calidad, históricos, alarmas, configuración y workflow.
3. Enlazar entidades visuales mediante `asset_id`; Babylon.js/GLB para web y Kit/OpenUSD para ingeniería.
4. Añadir roles y scopes desde el proveedor de identidad.
5. Mantener comandos deshabilitados hasta G8/G9.

**Salida:** la consola read-only inicial está disponible; cierre G7 exige OIDC, UX/roles completos, tendencias/alarmas y vista 3D sincronizada a asset_id.

### Sprint F — control, hardware y liberación

1. Construir Command Service sólo en modo simulado/SHADOW al inicio.
2. Validar límites dinámicos, calidad/frescura, aprobación, expiry, secuencia, idempotencia, ACK y feedback.
3. Adaptar comandos a una interfaz OEM específica sólo con documentación y autorización.
4. Validar protecciones, interlocks, fallback y emergencia con responsables eléctricos/OT.
5. Completar HIL, FAT, SAT y pruebas de fallo; mantener READ_ONLY si cualquier criterio no se satisface.

**Salida:** habilitación restringida y específica de instalación; nunca generalizar un ensayo a otro equipo/sitio.

## 6. Información y acciones que requieren al propietario

| Prioridad | Evidencia a aportar | Para qué desbloquea |
|---|---|---|
| P0 | Decisión de perfil: demostrador off-grid, conexión a red o sólo simulación; no mezclar perfiles | G0 y topología |
| P0 | Fotos legibles de placa/datasheet del CSUN165-36M y ubicación/orientación/sombreado | modelo FV y layout |
| P0 | Lista de cargas con placa, tensión, potencia, arranque/inrush, horario y simultaneidad | cálculo de demanda y autonomía |
| P0 | Si ya existen: marca/modelo exacto y manual de inversor/PCS, batería, BMS, MPPT y medidor | compatibilidad y protocolos |
| P1 | Fotos del tablero, protecciones, puesta a tierra y cableados existentes; sin abrir equipos energizados | levantamiento y seguridad |
| P1 | Medidas físicas del sitio, distancias, ventilación, exposición solar/lluvia/polvo y espacio de enclosure | diseño mecánico/eléctrico |
| P1 | Manuales OEM, register maps, firmware y restricciones de lectura/escritura | drivers Edge y control |
| P2 | Objetivo de precisión, presupuesto y calendario de calibración | adquisición/metrología |
| P2 | Modelo/código FV y artefactos AutoGluon que estén fuera del repositorio | auditoría y Twin Core |

No enviar secretos, passwords, claves privadas, tokens ni datos personales. No abrir ni medir internamente equipos energizados. Los levantamientos eléctricos y pruebas de protección deben ser efectuados por personal competente con procedimientos seguros.

## 7. Responsabilidad de ejecución

**Implementable directamente en repositorio:** contratos, API, migraciones, tests, CI, Edge framework desacoplado, simuladores de protocolo, servicios de modelo, frontend, visualización, telemetría simulada, documentación y herramientas de validación.

**Requiere evidencia del propietario/equipos:** topología real, placas/manuales, cargas, medidas, equipos comprados, permisos de conexión, condiciones del sitio, calibración, BOM aprobada y aceptación de commissioning.

**Requiere trabajo conjunto:** selección técnica, revisión de arquitectura, interfaces OEM, diseño eléctrico/mecánico, análisis de riesgos, pruebas HIL/FAT/SAT y autorización de control.

## 8. Definición de terminado

Nomoyra Grid Twin sólo puede declararse completo para un sitio/configuración concretos cuando:

- el perfil físico y su SLD están aprobados;
- la BOM y los instrumentos están trazados a requisitos;
- Edge captura y conserva datos verificables con calidad/procedencia;
- PostgreSQL/API/identidad/auditoría están desplegados y probados;
- los ocho gemelos implementados tienen evidencia acorde a su nivel L0–L4;
- el frontend principal y visualización están integrados por `asset_id`;
- el command plane cumple autorización, límites, interlocks, expiración y feedback;
- HIL/FAT/SAT y seguridad de la instalación están documentados;
- operación, backups, actualización, soporte y respuesta a fallos están probados.

Una plataforma completa no equivale a que una escena 3D abra, una API responda o una prueba CI pase. Es la trazabilidad de extremo a extremo entre equipo, señal, modelo, estado digital, usuario y evidencia física la que determina el cierre.

### Paquete de compra por etapas

- Etapa 1 (S/68.10 más envío): ESP32-S3 N16R8 (S/49.90), DS18B20 (S/8.50), resistor 4.7 kΩ (S/0.20), protoboard (S/5.00), jumpers 40x (S/4.50). Cable USB-C de datos S/10 sólo si no se tiene uno.
- Etapa 2 candidata (no comprar): PZEM-017 + shunt 100 A a S/110 listado localmente. Aprobación pendiente de MPS, topología, shunt dimensionado, 5 V auxiliar y RS485 aislado.
- Open-Meteo Forecast-only puede usarse en evaluación no comercial dentro de límites; Satellite Radiation/GHI está en Professional/Enterprise y requiere cotización.
- No se compran aún estación ambiental, BESS, PCS, MPPT, PLC, relés ni enclosure industrial.