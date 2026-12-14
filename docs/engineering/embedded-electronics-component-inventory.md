# Nomoyra Grid — inventario del subsistema electrónico embebido

**Documento:** NG-ENG-EE-001  
**Revisión:** 0.1  
**Estado:** arquitectura e inventario funcional; selección parcial; BOM no liberada.  
**Propósito:** identificar primero los componentes electrónicos necesarios para cubrir Nomoyra Grid Shield y su integración con Nomoyra Grid Twin. El dimensionamiento matemático integrado se desarrollará después de cerrar inventario e interfaces.

---

## 1. Alcance y separación de aplicaciones

Este inventario cubre el subsistema electrónico que adquiere señales del sistema energético, obtiene pronósticos, ejecuta supervisión local y entrega órdenes autorizadas a interfaces de actuación.

- **Nomoyra Grid Shield:** requiere estado energético, pronóstico, cálculo local de reserva, gestión de prioridades y mando supervisado de alimentadores secundarios.
- **Nomoyra Grid Twin:** requiere telemetría identificada, normalizada, fechada y con calidad/procedencia. El Edge Runtime y la plataforma reciben y persisten los datos.
- **Energy Systems Engine (ESE):** es una aplicación de ingeniería ejecutada fuera del controlador embebido. Selecciona, dimensiona y verifica equipos eléctricos; no requiere que el ESP32 ejecute ESE ni añade periféricos a la placa por sí misma.
- **Estación meteorológica propia:** expansión futura. La integración se prevé en la arquitectura, pero no es necesaria en la primera iteración mientras Open-Meteo cubra la covariable meteorológica requerida.

La DevKit es una plataforma de prototipado, no la PCB final. Sus GPIO no se conectan directamente a buses de potencia, bobinas, contactores ni señales de campo no acondicionadas.

## 2. Plataforma de control y firmware existente

### 2.1 Plataforma de prototipo

Se adopta como plataforma de desarrollo **ESP32-S3-DevKitC-1**. El firmware y README actuales del repositorio identifican la variante **N16R8** (módulo ESP32-S3-WROOM-1, 16 MB Flash y 8 MB PSRAM). La etiqueta de la placa física debe coincidir antes de fijar el perfil exacto de memoria y cerrar la asignación de pines.

La guía oficial de Espressif identifica las variantes comerciales de DevKitC-1 y sus diferencias de memoria. La placa admite alimentación por USB, pin de 5 V o pin de 3V3; se debe usar una sola opción de alimentación y respetar la guía de la revisión concreta.

**Estado:** plataforma de prototipo seleccionada en el repositorio; identificación física final pendiente.

### 2.2 Lo que ya existe

| Elemento | Estado registrado | Función |
|---|---|---|
| ESP32-S3-DevKitC-1 N16R8 | Presente en services/esp32-node/README.md | MCU de prototipo |
| Firmware ESP32-S3 + PlatformIO | Presente; alcance limitado | Adquisición de temperatura |
| Sonda DS18B20 | Soportada por firmware existente | Temperatura posterior del módulo FV |
| Resistencia 4.7 kΩ | Especificada en cableado existente | Pull-up OneWire a 3.3 V |
| USB-C de datos | Interfaz existente | Programación, depuración y serial |
| Edge Runtime en PC | Integrado en la arquitectura | Timestamp de recepción, SQLite outbox y publicación hacia plataforma |

El firmware actual **no** implementa todavía Modbus, SmartShunt/VE.Direct, adquisición del SDM120-M, cliente Open-Meteo, salidas de control ni accionamiento de relés. Esos bloques se incorporan por etapas; no se declaran como capacidades ya ejecutadas.

## 3. Inventario funcional de componentes

Estados: **EXISTENTE** = hay implementación o baseline en el repositorio; **REQUERIDO** = necesario para la función objetivo, MPN pendiente; **CANDIDATO** = referencia técnica a evaluar; **EXPANSIÓN** = no necesaria para la primera iteración; **HOLD** = no seleccionar hasta cerrar una discrepancia.

| ID | Bloque / función | Componente o familia | Estado | Observaciones |
|---|---|---|---|---|
| EE-01 | Control local | ESP32-S3-DevKitC-1 N16R8 | EXISTENTE / plataforma | Confirmar serigrafía y revisión física. No congelar pines antes de ello. |
| EE-02 | Programación y consola | USB-C de datos | EXISTENTE | Uso de laboratorio. Evitar fuentes de alimentación simultáneas incompatibles. |
| EE-03 | Temperatura de módulo | DS18B20 + pull-up 4.7 kΩ | EXISTENTE | Mide backsheet; no es temperatura ambiente ni de célula. |
| EE-04 | Adquisición MPPT | RS-485 / Modbus RTU del EPEVER XTRA2210N-XDS2 | REQUERIDO | Usar registros del manual exacto. Verificar sufijo, firmware, pinout y mapa; comenzar en read-only. |
| EE-05 | Interfaz física RS-485 | Transceptor/módulo RS-485 compatible con lógica 3.3 V, aislamiento galvánico y protección de bus | REQUERIDO | MPN pendiente. Definir aislamiento, alimentación de campo, TVS, terminación, polarización, conectores y DE/RE. |
| EE-06 | Medición AC | Eastron SDM120-M MID | SELECCIONADO EN ESE | Medición monofásica 1P2W y Modbus RTU; conexión directa hasta 45 A y 100–277 VAC según fabricante. Verificar order code y configuración física. |
| EE-07 | Medición neta de batería | Monitor DC externo con shunt y salida digital | REQUERIDO PARA SOC/Ibat | No tratar la Victron BAT512110740 como BMS con CAN/Modbus disponible. Su M12 EFS es señal externa EDS/ECS, no bus de telemetría. |
| EE-08 | Candidato de monitor de batería | Victron SmartShunt 300 A con VE.Direct | CANDIDATO | Rango de alimentación publicado 6.5–70 VDC, VE.Direct y exactitud de corriente publicada ±0.4 %. Verificar corriente admisible, capacidad de cortocircuito, instalación del shunt y configuración LiFePO4. No sustituye al BMS. |
| EE-09 | Interfaz SmartShunt–ESP32 | Interfaz VE.Direct aislada hacia UART/host | REQUERIDO SI SE ELIGE EE-08 | VE.Direct no es Modbus ni RS-485. No conectar directamente a GPIO por suposición; verificar niveles y aislamiento. |
| EE-10 | Medición FV | Telemetría PV del MPPT por Modbus | PRIMERA FUENTE | No añadir inicialmente otro medidor FV si los registros disponibles cubren Vpv, Ipv y Ppv con calidad suficiente. Instrumento independiente sólo si el plan metrológico lo exige. |
| EE-11 | Pronóstico meteorológico | Wi-Fi integrado + HTTPS/TLS hacia Open-Meteo | REQUERIDO | Integración obligatoria del producto. Cachear ubicación, horizonte, issue time, validez, unidades, origen y frescura. La pérdida de WAN no debe detener control local. |
| EE-12 | Integración Grid Twin | USB serial inicialmente; transporte de red como extensión | EXISTENTE / EXTENSIÓN | Reutilizar Edge Runtime, SQLite outbox, contratos y Platform API; no crear un segundo pipeline paralelo. |
| EE-13 | Alimentación de prototipo | USB regulado de laboratorio | EXISTENTE | Medir consumo real de DevKit y periféricos antes de seleccionar fuente permanente. |
| EE-14 | Alimentación de producto | DC/DC desde bus auxiliar a 5 V/3.3 V, con protección | REQUERIDO PARA PCB FUTURA | MPN pendiente. Calcular rango de entrada, transitorios, corriente pico, térmica, eficiencia, EMC, fusible, polaridad inversa y brownout. No alimentar la DevKit directamente desde batería. |
| EE-15 | Entradas digitales aisladas | Etapa DI para EFS, contactos auxiliares, alarmas y selector manual | REQUERIDO PARA CONTROL COMPLETO | Definir tensión de campo, polaridad, umbral, filtrado, aislamiento, diagnóstico y número de canales. |
| EE-16 | Salidas digitales aisladas | Módulo DO con driver externo para relés/contactores | REQUERIDO PARA ACTUACIÓN; DIFERIDO | Canales según número de alimentadores secundarios. Incluir realimentación física. GPIO no acciona bobinas ni contactos de potencia. |
| EE-17 | Maniobra de potencia | Relés/contactores externos | REQUERIDO CUANDO SE HABILITE ACTUACIÓN | Seleccionar según carga, tensión, corriente, inrush, categoría de empleo, frecuencia de maniobra y coordinación con protección. |
| EE-18 | Tiempo local | NTP mientras exista WAN; RTC respaldado si se requiere hora absoluta tras pérdida total de alimentación | CONDICIONAL | No congelar RTC hasta definir retención temporal y comportamiento tras apagado. |
| EE-19 | Registro local | Flash/NVS/LittleFS; microSD si la retención lo exige | EXISTENTE / EXPANSIÓN | Estimar volumen, frecuencia, vida de escritura y retención. El Edge host ya ofrece persistencia SQLite. |
| EE-20 | Segundo bus de campo | Segundo RS-485 aislado | EXPANSIÓN | Reservado para estación meteorológica Modbus, otro instrumento o segmentación de buses. |
| EE-21 | Ethernet cableado | Módulo externo tipo W5500 o equivalente | EXPANSIÓN | No necesario para el primer prototipo; evaluar cuando el despliegue exija red cableada. |
| EE-22 | CAN | Transceptor CAN físico, aislado cuando la instalación lo requiera | NO REQUERIDO AHORA | No instalar anticipadamente. Añadir sólo si un equipo real del alcance documenta CAN y se necesita. |
| EE-23 | Estación meteorológica | Estación/controlador RS-485 Modbus o Ethernet con sensores apropiados | EXPANSIÓN FUTURA | Open-Meteo cubre la integración inicial. Los sensores/transductores pertenecen al conjunto de estación. |
| EE-24 | Mantenimiento local | LEDs, botón de servicio, selector AUTO/BYPASS y conector de diagnóstico | REQUERIDO / DISEÑO POSTERIOR | Definir uso y enclavamiento sin habilitar maniobra insegura. |

## 4. Arquitectura de comunicación

| Origen/destino | Interfaz prevista | Datos / función | Estado |
|---|---|---|---|
| ESP32-S3 ↔ EPEVER XTRA2210N-XDS2 | UART ↔ RS-485 / Modbus RTU | Variables FV/MPPT expuestas por el mapa OEM | Verificar registros, escalas, permisos y pinout |
| ESP32-S3 ↔ Eastron SDM120-M | UART ↔ RS-485 / Modbus RTU | Vac, Iac, Pac, PF, frecuencia y energía | Seleccionado; verificar configuración y mapa |
| ESP32-S3 ↔ SmartShunt candidato | UART ↔ VE.Direct mediante interfaz aislada | Vbat, Ibat, Ah y SoC calculado por monitor | Candidato; validar aislamiento e interfaz |
| ESP32-S3 ↔ DS18B20 | OneWire | Temperatura posterior del módulo | Ya implementado |
| ESP32-S3 ↔ Open-Meteo | Wi-Fi + HTTPS/TLS | Pronóstico y covariables meteorológicas | Requerido; firmware pendiente |
| ESP32-S3 ↔ Grid Twin/Edge | USB serial inicialmente; red como extensión | Telemetría, eventos y diagnóstico | Reutilizar contratos existentes |
| ESP32-S3 ↔ DI/DO aisladas | GPIO lógicos hacia interfaz acondicionada | EFS, feedback, override y mando autorizado | Diseño pendiente |
| ESP32-S3 ↔ estación meteorológica | RS-485/Modbus RTU o Ethernet | Irradiancia y variables ambientales medidas localmente | Expansión |

RS-485 admite varios esclavos en un bus únicamente si direccionamiento, configuración serial, topología, carga eléctrica y temporización son compatibles. No se asume que EPEVER y Eastron deban compartir un puerto; si no son compatibles, se usarán segmentos independientes.

## 5. Selección priorizada por etapas

### Etapa A — prototipo de adquisición read-only

1. ESP32-S3-DevKitC-1 N16R8; identificar placa física.
2. DS18B20 y pull-up 4.7 kΩ, conservando firmware existente.
3. Interfaz RS-485 aislada compatible con lógica 3.3 V.
4. EPEVER XTRA2210N-XDS2 con manual y mapa exactos.
5. Eastron SDM120-M con manual y mapa exactos.
6. Wi-Fi para integrar Open-Meteo.
7. Integración con Edge Runtime por USB serial o transporte de red definido.

**Resultado esperado:** lectura digital validada, timestamp, unidad, calidad y trazabilidad; sin maniobra de potencia.

### Etapa B — observabilidad del BESS

1. Seleccionar un monitor DC bidireccional con shunt que cubra 12.8 V y las corrientes previstas.
2. Evaluar SmartShunt 300 A como candidato, incluida su interfaz VE.Direct aislada.
3. Verificar si hacen falta mediciones o señales EFS adicionales.
4. Mantener las protecciones y el BMS Victron como autoridad local.

**Resultado esperado:** estimación consistente del estado energético del banco usando tensión y corriente medidas, sin atribuir telemetría inexistente a la batería.

### Etapa C — control de cargas secundarias

1. Definir cantidad y características de los alimentadores secundarios.
2. Seleccionar DI/DO aisladas con canales suficientes.
3. Definir relés/contactores externos, contactos auxiliares y bypass manual.
4. Probar primero con cargas de señal/indicadores y salidas de potencia inhibidas.

**Resultado esperado:** comprobar mando → interfaz aislada → estado físico → realimentación antes de maniobrar cargas reales.

### Etapa D — producto modular

Añadir sólo por necesidad demostrada: segundo RS-485, estación meteorológica, RTC respaldado, almacenamiento extra, Ethernet, CAN, elemento seguro de identidad o SBC. No añadir todos por defecto ni dimensionar la PCB industrial antes de cerrar la matriz I/O.

## 6. Exclusiones deliberadas

- No medir buses PV/BESS/AC con divisores resistivos, ACS712, ZMPT101B o ADC de la DevKit.
- No accionar contactores ni relés de potencia directamente desde GPIO.
- No asumir que el M12 EFS de Victron es CAN, Modbus o lectura de SoC.
- No ejecutar ESE, una base de datos completa ni entrenamiento ML pesado dentro del ESP32.
- No exigir SBC Linux para la autonomía supervisora local.
- No incorporar CAN, Ethernet, microSD o estación meteorológica sin necesidad de interfaz demostrada.
- No declarar que el firmware actual ya lee Modbus, SmartShunt o Open-Meteo.
- No duplicar el pipeline USB/SQLite/MQTT/API que ya existe.

## 7. Gate para el dimensionamiento matemático

Primero cerrar:
1. Inventario de dispositivos reales y estado: seleccionado, poseído, inspeccionado o conectado.
2. SKU y revisión exactos de ESP32-S3 DevKitC-1.
3. Manuales, firmware, pinouts y mapas de comunicación.
4. Fuente digital elegida para batería.
5. Número de entradas/salidas y alimentadores controlados.
6. Interfaces físicas y estrategia de alimentación.

Después se desarrollará el expediente matemático integrado, con cálculos trazables para:
- fuente DC/DC y presupuesto de potencia;
- aislamiento, referencias de tierra, niveles lógicos y protección de interfaces;
- buses RS-485/VE.Direct, terminación, carga, tiempos y capacidad de adquisición;
- selección de shunt, corrientes máximas, caída, disipación y coordinación de protección;
- entradas/salidas, bobinas, contactores, transitorios, feedback y estados seguros;
- conductores, caída, ampacidad, cortocircuito, protección y puesta a tierra del sistema eléctrico;
- balance energético, resolución, incertidumbre, muestreo, latencia y almacenamiento;
- restricciones de control, reserva BESS y gestión de cargas de Grid Shield.

No se inventan rangos, MPN, ratings, pines ni estados seguros para completar tablas. Las incógnitas se mantienen HOLD y se resuelven con ficha OEM, inspección, cálculo o ensayo.

## 8. Certificación y alcance de esta fase

La arquitectura, inventario, cálculo preliminar, simulación y prototipo de laboratorio **no dependen de obtener una certificación de producto para poder desarrollarse**. Esta fase no solicita ni declara una certificación.

Esto no elimina la necesidad de diseñar con márgenes, protecciones, aislamiento, coordinación, prácticas seguras de laboratorio y criterios técnicos aplicables. Una instalación permanente, comercialización o conexión a infraestructura de terceros tendrá que determinar sus obligaciones legales y de evaluación de conformidad según uso y jurisdicción. No se declara exención regulatoria.

## 9. Fuentes y documentos de referencia

- Firmware actual: services/esp32-node/README.md y services/esp32-node/platformio.ini.
- Arquitectura de adquisición: docs/architecture/measurement-acquisition-requirements.md.
- Control supervisado: docs/architecture/supervisory-control.md.
- Baseline eléctrico: docs/engineering/ng-demo-165-electrical-baseline-and-ese-link.md.
- ESE, baseline NG-DEMO-165: data/reference_cases/ng-demo-165/device_selection_baseline.json en Energy Systems Engine, rama feat/main.
- Espressif, [ESP32-S3-DevKitC-1 User Guide](https://docs.espressif.com/projects/esp-dev-kits/en/latest/esp32s3/esp32-s3-devkitc-1/user_guide.html).
- Victron, [Lithium SuperPack NG — Installation / EFS](https://www.victronenergy.com/media/pg/Lithium_SuperPack_NG/en/installation.html) y [Technical Data](https://www.victronenergy.com/media/pg/Lithium_SuperPack_NG/en/technical-data.html).
- Victron, [SmartShunt — Technical Data](https://www.victronenergy.com/media/pg/SmartShunt/en/technical-data.html), [VE.Direct Protocol](https://www.victronenergy.com/upload/documents/VE.Direct-Protocol-3.34.pdf) y [VE.Direct FAQ](https://www.victronenergy.com/live/vedirect_protocol%3Afaq).
- Eastron, [SDM120-M User Manual V1.0](https://es.eastrongroup.com/eastrongroup/2025/03/22/eastronsdm120-musermanualv1.0.pdf).

**Criterio de aceptación:** el inventario identifica los bloques electrónicos y las decisiones abiertas sin congelar componentes no demostrados. No constituye BOM final, diseño liberado, permiso de energización ni certificación.
