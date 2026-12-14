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
| EE-05 | Interfaces físicas RS-485 | 2 × TI ISOW1412BDFMR, uno por bus independiente | CANDIDATO PARA ESQUEMÁTICO | RS-485 half-duplex aislado con DC/DC integrado. Añadir protección SM712, terminación seleccionable y polarización según topología. |
| EE-06 | Medición AC | Eastron SDM120-M MID | SELECCIONADO EN ESE | Medición monofásica 1P2W y Modbus RTU; conexión directa hasta 45 A y 100–277 VAC según fabricante. Verificar order code y configuración física. |
| EE-07 | Medición neta de batería | Monitor DC externo con shunt y salida digital | REQUERIDO PARA SOC/Ibat | No tratar la Victron BAT512110740 como BMS con CAN/Modbus disponible. Su M12 EFS es señal externa EDS/ECS, no bus de telemetría. |
| EE-08 | Candidato de monitor de batería | Victron SmartShunt 300 A con VE.Direct | CANDIDATO | Rango de alimentación publicado 6.5–70 VDC, VE.Direct y exactitud de corriente publicada ±0.4 %. Verificar corriente admisible, capacidad de cortocircuito, instalación del shunt y configuración LiFePO4. No sustituye al BMS. |
| EE-09 | Interfaz SmartShunt–ESP32 | TI ISO7721FDR + alimentación aislada RECOM R05C1TF05S-R y selección 3.3/5 V | CANDIDATO PARA ESQUEMÁTICO | VE.Direct usa UART; Victron advierte que los niveles dependen del producto (3.3 o 5 V) y recomienda aislamiento galvánico. Validar el SmartShunt exacto y el pinout antes de cerrar el conector. |
| EE-10 | Medición FV | Telemetría PV del MPPT por Modbus | PRIMERA FUENTE | No añadir inicialmente otro medidor FV si los registros disponibles cubren Vpv, Ipv y Ppv con calidad suficiente. Instrumento independiente sólo si el plan metrológico lo exige. |
| EE-11 | Pronóstico meteorológico | Wi-Fi integrado + HTTPS/TLS hacia Open-Meteo | REQUERIDO | Integración obligatoria del producto. Cachear ubicación, horizonte, issue time, validez, unidades, origen y frescura. La pérdida de WAN no debe detener control local. |
| EE-12 | Integración Grid Twin | USB serial inicialmente; transporte de red como extensión | EXISTENTE / EXTENSIÓN | Reutilizar Edge Runtime, SQLite outbox, contratos y Platform API; no crear un segundo pipeline paralelo. |
| EE-13 | Alimentación de prototipo | USB regulado de laboratorio | EXISTENTE | Medir consumo real de DevKit y periféricos antes de seleccionar fuente permanente. |
| EE-14 | Alimentación de producto | DC/DC desde bus auxiliar a 5 V/3.3 V, con protección | REQUERIDO PARA PCB FUTURA | MPN pendiente. Calcular rango de entrada, transitorios, corriente pico, térmica, eficiencia, EMC, fusible, polaridad inversa y brownout. No alimentar la DevKit directamente desde batería. |
| EE-15 | Entradas digitales aisladas | 4 × TI ISO1212DBQR (8 canales totales) | CANDIDATO PARA ESQUEMÁTICO | Receptores de entrada digital aislada; diseños 9–300 V DC/AC con resistencias externas. Configurar por señal EFS, feedback, alarmas y bypass. Verificar umbrales y agrupación de referencias en datasheet. |
| EE-16 | Salidas digitales aisladas | Toshiba TLP291-4 + TI TPL7407LDR + RECOM R05C1TF05S-R | CANDIDATO PARA ESQUEMÁTICO | Cuatro órdenes aisladas y cuatro drivers low-side. TPL7407L: salida máx. 40 V y rating hasta 600 mA/ch sujeto a límites térmicos. Alcance inicial: bobinas/interfaz externa 12/24 V, no cargas de potencia. |
| EE-17 | Maniobra de potencia | Relés/contactores externos | REQUERIDO CUANDO SE HABILITE ACTUACIÓN | Seleccionar según carga, tensión, corriente, inrush, categoría de empleo, frecuencia de maniobra y coordinación con protección. |
| EE-18 | Tiempo local | Analog Devices DS3231SN# + batería de respaldo | CANDIDATO PARA ESQUEMÁTICO | RTC I²C con respaldo para conservar hora tras pérdida total de alimentación; NTP corrige/sincroniza cuando existe conectividad. |
| EE-19 | Registro local | Flash/NVS/LittleFS; microSD si la retención lo exige | EXISTENTE / EXPANSIÓN | Estimar volumen, frecuencia, vida de escritura y retención. El Edge host ya ofrece persistencia SQLite. |
| EE-20 | Segmentos de campo | 2 × RS-485 aislados independientes en Rev. A | CANDIDATO PARA ESQUEMÁTICO | Un bus dedicado al MPPT y otro al SDM120-M. Un tercer bus para estación meteorológica futura queda como expansión. |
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


## 10. Propuesta de BOM para la PCB portadora ESP32-S3 — Rev. A

**Decisión:** la primera PCB será una carrier board donde se inserta la ESP32-S3-DevKitC-1 N16R8 mediante conectores hembra. No se duplica MCU, memoria, Wi-Fi ni USB de programación. La PCB añade alimentación protegida, interfaces aisladas, E/S y conectores de campo.

Los MPN indicados son candidatos concretos para captura de esquemático. No equivalen a BOM liberada para compra o fabricación.

### 10.1 Componentes para el primer esquemático

| Ref. | Componente / MPN candidato | Cant. | Función y decisión |
|---|---|---:|---|
| U1 | ESP32-S3-DevKitC-1 N16R8, enchufable | 1 | Control local, Wi-Fi, HTTPS/Open-Meteo, lógica Grid Shield y conexión Grid Twin. |
| U2 | Analog Devices LTC4368IDD-1#PBF | 1 | Protección UV/OV, polaridad inversa y sobrecorriente; requiere dos MOSFET N externos back-to-back, resistencia de sensado y red de ajuste. |
| U3 | TI LMR36520FADDAR | 1 | Buck síncrono 4.2–65 V a 5 V, hasta 2 A, para alimentar la entrada 5 V de la DevKit. Requiere inductor, capacitores, realimentación y layout de referencia. |
| U4, U5 | TI ISOW1412BDFMR | 2 | RS-485 half-duplex aislado, con DC/DC integrado: bus dedicado EPEVER y bus dedicado Eastron. |
| D1, D2 | Littelfuse SM712-02HTG | 2 | Protección TVS de las líneas A/B en cada segmento RS-485. |
| RTERM1, RTERM2 | 120 Ω con jumper/DIP | 2 | Terminación seleccionable de cada bus; activar según topología y terminación presente en el equipo OEM. |
| U6–U9 | TI ISO1212DBQR | 4 | Ocho entradas digitales aisladas para feedback de cuatro salidas, EFS/EDS/ECS, alarmas y bypass. Confirmar agrupación de canales y referencia según datasheet. |
| U10 | Toshiba TLP291-4, variante CTR adecuada | 1 | Cuatro canales ópticos para separar órdenes lógicas de la etapa de drivers. |
| U11 | TI TPL7407LDR | 1 | Array de siete drivers NMOS low-side; cuatro canales previstos, tres de reserva. Salida máxima 40 V; corriente por canal sujeta a límite térmico del encapsulado. |
| U12 | RECOM R05C1TF05S-R | 1 | DC/DC aislado de 1 W para el lado de campo de TLP291-4/TPL7407L; rail aislado de 5 V. |
| U13 | TI ISO7721FDR | 1 | Aislador digital bidireccional 1/1 para UART VE.Direct del SmartShunt. |
| U14 | RECOM R05C1TF05S-R | 1 | Alimentación aislada separada de VE.Direct. Selección de 3.3/5 V en el lado Victron según variante; no unir esta referencia con la del driver de salidas. |
| U15 | Analog Devices DS3231SN# | 1 | RTC I²C con respaldo de batería para timestamps durante pérdida total de WAN/alimentación. |
| U16 | TI TPS3435JFMAFDSER | 1 | Watchdog externo programable. Su salida debe generar reset y bloquear físicamente el permiso común de DO. |
| J1 | Terminal de entrada auxiliar DC, 2 polos | 1 | Entrada de alimentación electrónica; no conectar directamente a PV ni a AC. Rating y sección pendientes del rango auxiliar real. |
| J2, J3 | Terminales RS-485 A/B/REF, 3 polos | 2 | Puertos independientes para EPEVER y SDM120-M. |
| J4 | Conector/harness VE.Direct 4 pines | 1 | Puerto SmartShunt. Footprint y orientación pendientes de confirmar cable y pinout exactos. |
| J5 | Conector DI | 1 | Ocho entradas de campo con identificación de canal y rango. |
| J6 | Conector DO | 1 | Cuatro salidas low-side para bobinas/interfases externas; fuente de bobinas externa. No son contactos de potencia. |
| J7 | Conector DS18B20 | 1 | Reutiliza el sensor de temperatura posterior FV y pull-up 4.7 kΩ. |
| J8 | Headers hembra de DevKit | 2 tiras | Permiten insertar/retirar ESP32-S3-DevKitC-1 sin soldar el módulo a la carrier. |
| BT1 | Portabatería CR2032 compatible con DS3231 | 1 | Respaldo del RTC; celda no recargable. |

### 10.2 Pasivos y protección que deben figurar

- Entrada DC: fusible reemplazable, TVS seleccionado tras definir máximo continuo/transitorio, protección de polaridad con LTC4368/MOSFET externos, filtro EMI y capacitores de bulk/desacoplo.
- Buck: inductor, capacitores de entrada/salida, realimentación y bootstrap conforme a hoja de datos/referencia del LMR36520.
- RS-485: resistencias fail-safe/bias, terminación seleccionable de 120 Ω, puntos de prueba y protección ESD/surge. No fijar bias ni terminación sin conocer bus y equipos.
- ISO1212: red de entrada por canal (resistencia de sensado/umbral), filtrado y protección para 24 V industriales y señal EFS. No conectar señales de tensión desconocida directamente.
- TLP291-4: resistencias limitadoras de LED, pull-ups del lado aislado y red de apagado por defecto.
- TPL7407L: estado por defecto, retorno de campo y pin de clamp conectado según datasheet; bornes para fuente externa de bobinas.
- Watchdog: configuración temporal y conexión hardware a RESET y DO_INHIBIT.
- RTC: desacoplo I²C, batería de respaldo y pull-ups compatibles con 3.3 V.
- Todas las E/S: conectores polarizados, protección de línea, etiquetas y puntos de prueba.

### 10.3 Recursos y asignación funcional inicial

| Recurso | Canales | Uso |
|---|---:|---|
| UART1 + ISOW1412 #1 | RS-485 1 | EPEVER XTRA2210N-XDS2 |
| UART2 + ISOW1412 #2 | RS-485 2 | Eastron SDM120-M |
| UART3 + ISO7721 | VE.Direct | Victron SmartShunt externo |
| OneWire | 1 | DS18B20 |
| I²C | 1 bus | DS3231 |
| DI | 8 | 4 feedback, EFS/EDS/ECS, alarmas y override |
| DO | 4 | Mando aislado a relés/interfases externas |
| Wi-Fi | Integrado | Open-Meteo HTTPS y conectividad según firmware |
| USB | DevKit | Programación, consola y depuración de laboratorio |

### 10.4 Límites y verificaciones específicas

1. **Salidas:** el TPL7407L admite hasta 40 V de salida y su corriente por canal está sujeta a condiciones térmicas. Rev. A se orienta a bobinas/interfases de 12/24 V. No se declara compatible con bobinas de 48 V ni con cuatro fuentes de bobina eléctricamente independientes.
2. Los DO no alimentan cargas ni interrumpen conductores de potencia. Conducen interfaces/relés/contactores externos, seleccionados por tensión, corriente de bobina, inrush y coordinación.
3. Los relés/contactores de riel DIN, SmartShunt, fusible EFS, shunt y SDM120-M son externos a la PCB.
4. **VE.Direct:** Victron confirma UART y advierte que los niveles pueden ser 3.3 o 5 V según producto; recomienda aislamiento galvánico. El rail seleccionable 3.3/5 V y el ISO7721 se validarán con el SmartShunt SHU050130050 y cable exacto antes de fabricar.
5. **EFS:** la salida Lithium SuperPack NG está flotante a 0 V en operación normal y, cuando se activa, entrega +Vbat respecto al negativo de batería, hasta 250 mA. Victron exige fusible rápido 315 mA, DC ≥32 V, cerca del positivo de batería. Esa protección va en el cableado externo; la PCB solo lee la señal mediante entrada acondicionada.
6. El front-end admite candidatos con rangos amplios (LTC4368 hasta 60 V de operación; LMR36520 4.2–65 V), pero no se aprueba conexión a un bus de 48 V hasta calcular tensión máxima de carga, transitorios y margen de protección.
7. No se incorporan en Rev. A CAN, Ethernet/W5500, microSD, SBC ni estación meteorológica local. Un tercer RS-485 para meteo queda como expansión.
8. No se fijan GPIO, valores de resistencias, MOSFET externos, TVS de entrada, fusible, ancho de pistas, cobre, clearance/creepage ni stack-up. Corresponden al dimensionamiento y revisión eléctrica posterior.

### 10.5 Fuentes primarias de los candidatos

- TI ISOW1412: https://www.ti.com/product/ISOW1412 — RS-485 aislado, 500 kbps y DC/DC integrado.
- TI ISO1212: https://www.ti.com/product/ISO1212 — receptor digital aislado dual; 9–300 V con resistencias externas.
- TI TPL7407L: https://www.ti.com/product/TPL7407L — driver NMOS low-side de siete canales, salida 40 V.
- Toshiba TLP291-4: https://toshiba.semicon-storage.com/us/semiconductor/product/isolators-solid-state-relays/detail.TLP291-4.html — fotocoplador cuádruple.
- TI LMR36520: https://www.ti.com/product/LMR36520 — buck 4.2–65 V, 2 A; MPN LMR36520FADDAR.
- Analog Devices LTC4368: https://www.analog.com/en/products/ltc4368.html — protección UV/OV, polaridad inversa y sobrecorriente.
- TI TPS3435: https://www.ti.com/product/TPS3435 — watchdog externo programable.
- Analog Devices DS3231: https://www.analog.com/en/products/ds3231.html — RTC I²C.
- RECOM R05C1TF05S-R: https://recom-power.com/en/products/dc-dc-converters/dc-dc-converters-regulated/rec-s-RxxC1TFxxS.html — DC/DC aislado 1 W, salida 3.3/5 V seleccionable según alimentación.
- Littelfuse SM712: https://www.littelfuse.com/assetdocs/tvs-diode-array-spa-sm712-datasheet — protección para RS-485.
- Victron SmartShunt: https://www.victronenergy.com/media/pg/SmartShunt/en/technical-data.html — VE.Direct y datos de medida.
- Victron VE.Direct FAQ: https://www.victronenergy.com/live/vedirect_protocol:faq — UART, pinout y niveles 3.3/5 V según producto.
- Victron Lithium SuperPack NG, EFS: https://www.victronenergy.com/media/pg/Lithium_SuperPack_NG/en/installation.html — comportamiento EFS, límites y fusible requerido.

**Estado de liberación:** BOM candidata para captura y revisión del esquemático Rev. A. No es liberación para compra masiva, fabricación, energización ni actuación física.
