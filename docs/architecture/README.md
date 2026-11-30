# Arquitectura objetivo — Nomoyra Grid Twin

**Referencia:** NG-ARCH-REV-001 · revisión 0.1 · 29-11-2026  
**Estado:** arquitectura objetivo propuesta; pendiente de Architecture Review Board y de verificación completa de código, hardware y protocolos OEM.

Este documento organiza las decisiones que gobiernan la implementación. No declara que los servicios, drivers, modelos o enlaces físicos ya estén implementados.

## 1. Dominios funcionales

La plataforma se descompone en dominios con responsabilidades independientes:

1. **Physical Energy System / OT:** generación FV, conversión, BESS/BMS, cargas, distribución y protecciones locales.
2. **Measurement & Acquisition:** instrumentos, transductores, sensores, sincronización, calibración y canales de adquisición. Nuevo diseño requisito-primero; NMY-PA-001 está retirado.
3. **Edge Acquisition Runtime:** drivers de lectura documentados, normalización, validación, timestamps, buffer local y publicación.
4. **Data Platform:** broker de eventos, ingesta, persistencia, identidad, activos, auditoría y API.
5. **Twin Core / EMS:** estado digital, modelos, estimación, balance, validación, forecasting, escenarios y optimización.
6. **Supervisory Control:** autorización de consignas, validación de restricciones, command lifecycle, adaptador de comandos Edge y auditoría.
7. **3D / Product Experience:** Omniverse Kit/OpenUSD para autoría e ingeniería de alta fidelidad; React/Babylon.js/GLB para web; WebRTC opcional para streaming remoto.
8. **Engineering Workbench:** CAD/BIM, EPLAN, modelos CAE y generación/validación de artefactos; no confundir con el runtime de producción.

## 2. Separación de planos

### Data plane
Equipos y canales de medida → adaptadores de adquisición → normalización/calidad → buffer Edge → MQTT/TLS → ingesta → PostgreSQL/Twin Core → REST y WebSocket/SSE → clientes autorizados.

La telemetría debe conservar origen, mapa/version, unidad, signo, timestamps, calidad y procedencia. Los datos stale, fuera de secuencia o con mapa desconocido no se presentan como GOOD.

### Command plane
Usuario → interfaz → API/RBAC → Command Service → candidato EMS → Constraint Validator → aprobación según política → Edge Command Adapter → interfaz OEM documentada → ACK y feedback medido → auditoría.

No existe ruta directa desde el navegador, WebRTC, escena USD o Grafana hacia un actuador. El canal de comandos no se transporta como telemetría genérica.

## 3. Responsabilidades de tecnología

| Tecnología | Responsabilidad |
|---|---|
| PostgreSQL | Persistencia relacional canónica, configuración, telemetría, versiones, escenarios y auditoría |
| MQTT 5 / Mosquitto | Mensajería pub/sub de eventos y telemetría; TLS y ACL |
| Modbus RTU/TCP, CAN o API OEM | Interfaces de campo únicamente cuando el equipo y sus manuales las documenten |
| OPC UA | Fachada semántica opcional; no requisito universal |
| Python | Model services, ETL, forecasting, optimización, simulación y validación |
| React + TypeScript | Experiencia principal de producto y workflows autorizados |
| Babylon.js + GLB/glTF | Visualización web ligera asociada mediante asset_id |
| NVIDIA Omniverse Kit + OpenUSD | Autoría, composición e inspección 3D de ingeniería de alta fidelidad |
| WebRTC | Streaming remoto opcional del runtime Kit; no bus OT |
| Grafana | Observabilidad técnica y dashboards operacionales; no reemplaza la UI de producto |
| Docker Compose | Despliegue reproducible del prototipo; Kubernetes no es requisito de esta fase |
| OpenModelica / Simcenter Amesim | Un simulador multidominio principal por modelo/caso de uso; elección pendiente de prueba y licencia |
| FMI/FMU | Intercambio de modelos compatibles; no es simulador ni garantiza equivalencia numérica o tiempo real |

Revit se reserva a BIM/site e infraestructura; Siemens Designcenter (NX) a diseño mecánico; EPLAN Electric P8 a esquemas, cableado y documentación eléctrica.

## 4. Principios del gemelo digital

Un gemelo requiere activo identificado, estado sincronizado, señales con calidad/procedencia, modelo o estimador ejecutable y criterios de validación. OpenUSD/GLB proporciona representación y composición, no sustituye a PostgreSQL ni al bus de telemetría.

Niveles:
- L0 geométrico: geometría y asset_id verificados.
- L1 descriptivo: sombra sincronizada con datos, timestamps y calidad.
- L2 modelo/estimación: parámetros calibrados, estados inferidos y residuales.
- L3 predictivo/híbrido: forecast, escenarios y comparación medida/simulada.
- L4 control supervisado: consignas verificadas, RBAC, interlocks, OEM protocol y V&V.

## 5. Límites de diseño

- Las protecciones del BMS y PCS permanecen locales.
- La opción B de control supervisado está adoptada como decisión arquitectónica; la habilitación física depende de la compatibilidad OEM y de superar gates de seguridad y validación.
- El PLC es opcional y sólo se incorpora ante requisitos demostrados de E/S determinista, secuencias locales o enclavamientos externos no cubiertos por el controlador OEM.
- El modelo físico FV existente y AutoGluon-TimeSeries se auditan e integran por separado. No introducir pvlib ni reemplazar los artefactos sin una comparación documentada.
- El primer demostrador documentado es off-grid. El perfil conectado a red permanece separado hasta resolver formalmente la discrepancia documental.
- No seleccionar hardware, rangos de medida, clases de precisión, fusibles o conductores sin topología y requisitos aprobados.
- Ningún comando físico se habilita sin manual OEM, mapa/protocolo, límites, interlocks, ACK, feedback, fallback definido y pruebas MiL/SiL/HIL/FAT/SAT.

## 6. Gates de madurez

| Gate | Cierre requerido |
|---|---|
| G0 | Configuración de sistema/perfil y topología de referencia resueltos |
| G1 | Requisitos de medición y adquisición por punto aprobados |
| G2 | Topología de potencia y compatibilidad de equipos documentadas |
| G3 | Arquitectura de instrumentación y BOM revisadas |
| G4 | Diseño eléctrico y mecánico detallado |
| G5 | Adquisición Edge, calidad, sincronización, buffer y seguridad probados |
| G6 | Modelos FV, forecasting, BESS, PCS, cargas y sistema integrados y validados |
| G7 | Escena y geometría vinculadas al Asset Registry por asset_id |
| G8 | Command API, RBAC, restricciones, expiración, adaptador OEM y auditoría diseñados |
| G9 | HIL/FAT/SAT, inyección de fallos y feedback verificados |
| G10 | Operación, alarmas, respaldos, actualizaciones, soporte y ciberseguridad |

Los gates no se consideran cerrados por la existencia de carpetas o diagramas; requieren evidencia reproducible.


## 7. Documentos de ingeniería y evidencia

- [Requisitos del Measurement & Acquisition Subsystem](measurement-acquisition-requirements.md)
- [Estado de implementación y evidencia](implementation-status.md)
- [Plan maestro de ejecución de ingeniería (software y hardware)](../engineering/implementation-roadmap.md)
- [Contrato de telemetría Edge/MQTT](../engineering/edge-telemetry-interface.md)
- [Desarrollo del Edge Acquisition Runtime](../development/edge-runtime.md)
- [Desarrollo de Platform Web](../development/platform-web.md)
- [Hoja de captura de sitio, equipos y puntos de medición](../engineering/site-and-equipment-data-capture.md)
