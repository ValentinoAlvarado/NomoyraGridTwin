# Measurement & Acquisition Subsystem — requisitos de arquitectura

**Estado:** requisitos pendientes de cierre; no existe BOM ni SKU aprobado.  
**Regla de diseño:** requisito y mapa de puntos primero; selección de instrumento/componente después.

NMY-PA-001 está retirado. No se reutilizan sus circuitos, PCB, firmware, microcontrolador, aislamiento, topología ni componentes. Este documento define el nuevo subsistema de medición/adquisición de forma independiente y neutral respecto del fabricante.

## 1. Objetivo

Adquirir magnitudes eléctricas y ambientales de forma trazable, con escalas, incertidumbre, timestamps, calidad, calibración y diagnóstico de canal. El subsistema puede combinar instrumentos comerciales, transductores, sensores, módulos DAQ, sincronización y accesorios adecuados a su función.

## 2. Mapa de puntos que debe cerrarse

| Punto | Magnitudes previstas | Rango que debe determinarse a partir de |
|---|---|---|
| PV DC | Vdc, Idc, Pdc, Wh; irradiancia y temperatura si el modelo lo requiere | Voc en frío, Isc, límite MPPT y cantidad de strings |
| BESS DC | Vbat, Ibat bidireccional, Pbat, Ah/Wh y temperatura | Tensión/corriente máxima de carga/descarga y transitorios |
| PCS AC | Vrms, Irms por fase, P, Q, S, PF, frecuencia, Wh/varh y estado | Fases, tensión/corriente nominal, overload e inrush |
| PCC/grid | V/I por fase, import/export, P/Q/S/PF/f y energía | Sólo perfil conectado a red; topología PCC y rating |
| Load feeders | V/I/P/Q/S/PF/Wh, estado y eventos de actuación | Protección de circuito, tipo de carga y simultaneidad |
| Señales BMS | SOC/SOH expuestos, tensión min/max de celda, temperatura, límites y faults | Protocolo, firmware y mapa OEM |
| Ambiente | G_POA, temperatura ambiente/módulo; humedad/viento sólo si modelo lo requiere | Dominio de validez del modelo FV y ubicación |

La matriz final debe asociar cada punto a asset_id, equipo, canal, magnitud, AC/DC, fase, sentido positivo, unidad, rango, precisión, resolución, sample rate, protocolo y certificado/calibración.

## 3. Frecuencia y sincronización

- Telemetría energética EMS: 1 Hz es objetivo inicial a validar, no requisito universal.
- Ensayos dinámicos: aumentar, por ejemplo, a 10–100 Hz sólo cuando el fenómeno y el ancho de banda lo exijan.
- Forma de onda, armónicos y calidad de energía: analizador dedicado con método/estándar apropiado.
- V/I deben sincronizarse cuando se calcule potencia.
- Conservar timestamp del dispositivo, timestamp de adquisición Edge y timestamp de recepción backend.
- NTP se considera suficiente para supervisión típica; PTP sólo si ensayos o sincronización multicanal lo exigen.

No exigir alta frecuencia a todo el sistema: separar adquisición EMS, caracterización dinámica y power-quality.

## 4. Rendimiento metrológico

Cerrar por punto y por uso:

- Incertidumbre permitida del balance/experimento y presupuesto de incertidumbre de cadena completa.
- Precisión del instrumento y transductor, deriva térmica, offset, ancho de banda y linealidad.
- Resolución efectiva/ENOB y cuantización.
- Frecuencia de muestreo, latencia, skew y pérdida de paquetes.
- Calibración trazable, referencia, fecha, incertidumbre, vencimiento y factores de corrección.

No asignar un rango universal (p.ej. 0–600 V o ±100 A), clase de precisión única o frecuencia universal antes de cerrar topología, corriente y objetivo de medida.

## 5. Seguridad eléctrica, aislamiento y EMC

Seleccionar instrumentos con rating y documentación adecuados para tensión de trabajo, categoría de medición, sobretensión, ambiente y montaje. No presumir aislamiento porque el instrumento use Modbus o porque se conecte a un gateway.

Especificar segregación, cableado, apantallamiento, puesta a tierra, protección, inmunidad EFT/surge/ESD/RF, IP, disipación y acceso de mantenimiento en el sistema montado.

## 6. Interfaces y datos

- Modbus RTU/TCP para instrumentos/PCS OEM cuando esté documentado.
- CAN para BMS sólo según autorización y especificación del fabricante.
- MQTT 5/TLS desde Edge hacia plataforma.
- OPC UA es una fachada semántica opcional, no requisito general.
- Cada canal debe definir escala, signo, unidad, rango, register-map version, estado, calidad y procedencia.
- Datos no válidos/no disponibles/stale no se sustituyen silenciosamente por estimaciones.

## 7. Gate de selección

Antes de comparar referencias comerciales se requiere: topology/site configuration record, Measurement Point Schedule, Interface Requirements, accuracy/uncertainty budget, condiciones ambientales, frecuencia, sincronización, calibración, EMC/aislamiento, interfaces, mantenibilidad y presupuesto.

La selección comercial/BOM sólo comienza después de aprobar esos requisitos. El PLC no se exige por defecto: sólo se incorpora cuando la necesidad de E/S determinista, secuencias o interlocks externos no esté cubierta por el controlador OEM y gateway.
