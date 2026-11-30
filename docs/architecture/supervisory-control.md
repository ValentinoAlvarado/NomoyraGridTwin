# Control supervisado BESS/PCS

## 1. Decisión y límite

La opción B —control supervisado desde Nomoyra hacia el controlador BESS/PCS— es una decisión arquitectónica. No demuestra que el hardware actual acepte comandos ni habilita escrituras físicas por sí sola.

La ejecución física permanece deshabilitada hasta verificar SKU, firmware, manual OEM, mapa de registros/API, modos, permisos, límites, acknowledgements, fallback y pruebas HIL/FAT/SAT. BMS y PCS mantienen sus protecciones locales.

## 2. Data plane — telemetría

1. Los equipos físicos, BMS e instrumentos producen señales/registros.
2. Los adaptadores leen únicamente interfaces documentadas; aplican escalas, unidades, signos y mapa versionado.
3. Acquisition Runtime valida rango, calidad, timestamps, secuencia, skew y estado de comunicación.
4. El buffer Edge conserva eventos ante caída de WAN; no inventa ni extrapola datos.
5. MQTT 5/TLS transporta eventos con ACL.
6. Ingestion valida esquema, deduplica y persiste.
7. Twin Core actualiza estado por asset_id, frescura, calidad y residuales.
8. API y WebSocket/SSE exponen estado autorizado. USD/GLB se sincroniza por asset_id.

## 3. Command plane — consignas

1. El usuario solicita una estrategia/setpoint en la UI. La UI no conoce direcciones Modbus/CAN ni controla actuadores.
2. API valida identidad, RBAC, tenant/site/asset y registra actor, motivo y timestamp.
3. EMS genera candidato con target, valor, unidad, límites, rampa, horizonte, expiración, versión de modelo/forecast y justificación.
4. Constraint Validator comprueba frescura/calidad, topología, límites dinámicos BMS/PCS, SOC, temperatura, modo, alarmas y estado de comunicación.
5. La política exige aprobación según rol/riesgo; se vincula la aprobación a command_id y secuencia monotónica.
6. Command Service registra la orden y la entrega al Edge Command Adapter por canal restringido.
7. Edge valida integridad, expiración, secuencia, idempotencia, target permitido y mapa OEM vigente.
8. Sólo entonces traduce a la interfaz OEM documentada.
9. El controlador OEM acepta/rechaza y ejecuta dentro de sus límites; puede limitar o ignorar la consigna.
10. ACK y feedback medido se correlacionan con command_id; Twin Core verifica target versus observado.
11. Audit Service conserva propuesta, aprobación, resultado de validación, payload normalizado, ACK/rechazo, feedback y actor.

## 4. Estados de control

Estados posibles del dominio: `DISABLED`, `READ_ONLY`, `SHADOW`, `PROPOSED`, `AWAITING_APPROVAL`, `VALIDATING`, `DISPATCHING`, `ACK_PENDING`, `VERIFYING`, `ACTIVE`, `DEGRADED_SAFE`, `FAULT`.

La máquina de estados real y sus transiciones deben versionarse y probarse. No se debe asumir transición directa a ACTIVE tras enviar un comando.

## 5. Interlocks mínimos

| Clase | Validación / autoridad |
|---|---|
| Autorización | RBAC, scope tenant/site/asset, actor, motivo y aprobación |
| Frescura | Timestamp, edad del dato, continuidad de secuencia y salud del reloj |
| Calidad | Rechazar GOOD insuficiente, BAD, STALE o NOT_AVAILABLE para control |
| Límites eléctricos | P/Q/S, V, I, frecuencia, rampa y DC bus; envelope OEM |
| Batería | SOC, temperatura, tensión de celda, corriente y alarmas; autoridad local BMS |
| Estado del equipo | Modo, disponibilidad, fallos y remote/local enable OEM |
| Seguridad funcional | Interlocks físicos y emergencia en hardware/control local apropiado |
| Gobierno del comando | Expiración, idempotencia, monotonic sequence, anti-replay, rate limit y ACK |
| Verificación | Medición posterior, tolerancia y timeout |

## 6. Pérdida de comunicaciones y datos stale

No despachar comandos nuevos cuando estado, mediciones o límites sean stale/desconocidos. Toda orden expira. El Edge ignora órdenes vencidas y el controlador OEM continúa con el modo local seguro definido por fabricante. No asumir que cero potencia, apertura de contactor u otro fallback sea universal.

## 7. Verificación requerida

MiL/SiL/HIL, FAT y SAT deben probar: pérdida de enlace, dato stale, desfase de reloj, límite excedido, orden duplicada, secuencia repetida, rechazo OEM, ACK ausente, feedback fuera de tolerancia, expiración, recuperación y auditoría. Ninguna escritura física se habilita antes de aprobar esta evidencia.
