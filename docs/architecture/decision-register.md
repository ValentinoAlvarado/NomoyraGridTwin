# Registro de decisiones arquitectónicas

Las decisiones siguientes se consolidan a partir de NG-ARCH-REV-001 y del baseline del propietario. La etiqueta de estado distingue una decisión de arquitectura de su implementación física.

| ID | Decisión | Estado |
|---|---|---|
| ADR-001 | NMY-PA-001 queda retirado; no se reutilizan hardware, PCB, firmware, topología ni aislamiento | Adoptada por el propietario |
| ADR-002 | Nuevo Measurement & Acquisition Subsystem requisito-primero, sin SKU ni BOM hasta revisión | Adoptada por el propietario |
| ADR-003 | Control supervisado BESS/PCS desde Nomoyra (opción B), con autorización, límites, interlocks, expiración, ACK y auditoría | Decisión adoptada; habilitación física condicionada |
| ADR-004 | NG-DEMO-165 y NG-OFFGRID-REF permanecen off-grid; NG-GRID-CONNECTED-REF es perfil independiente | Baseline documental off-grid; discrepancia con manuscrito pendiente de resolución formal |
| ADR-005 | Controlador OEM BESS/PCS mantiene la autoridad local; PLC/remote I/O sólo si requisitos externos lo justifican | Regla arquitectónica |
| ADR-006 | OpenUSD para escena; Omniverse Kit para ingeniería; Babylon.js/GLB para web; WebRTC sólo para streaming remoto | Arquitectura objetivo |
| ADR-007 | Un simulador multidominio principal por modelo/caso de uso; OpenModelica primera opción de bajo coste y Amesim como alternativa | Selección pendiente de prueba/licencia |
| ADR-008 | PostgreSQL como persistencia canónica; MQTT para mensajería; Grafana para observabilidad y no como UI principal | Arquitectura propuesta |
| ADR-009 | Contratos de datos con identidad estable, timestamps separados, calidad, procedencia y versionado | Regla de arquitectura objetivo |
| ADR-010 | Separación del data plane y command plane; no permitir conexión directa UI/3D→actuador | Regla no negociable de seguridad |

## Decisiones pendientes que bloquean selección o liberación

- D-01: cerrar configuración física inicial off-grid y reconciliar el manuscrito conectado a red.
- D-02: definir cargas, potencia, arranque, simultaneidad y autonomía.
- D-03: elegir topología DC-coupled o equipo híbrido tras comprobar rango MPPT, batería y PCS.
- D-04: definir química, tensión y capacidad del BESS.
- D-05: aprobar puntos de medida, rangos, precisión, resolución, sample rate y presupuesto de incertidumbre.
- D-06: seleccionar gateway/adquisición y cerrar puertos, protocolos, buffer, watchdog y ciclo de vida.
- D-07: confirmar soporte OEM de comandos, registros escribibles, ACK, modos y límites.
- D-08: elegir simulador principal y probar exportación/importación FMI cuando aplique.
- D-09: cerrar herramientas CAD/BIM y formatos de intercambio según licencias.
- D-10: dimensionar despliegue de Kit/WebRTC y viewer web.

Un candidato conversacional no equivale a una selección, compra o aprobación técnica.
