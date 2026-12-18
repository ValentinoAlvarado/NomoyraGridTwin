# Measurement & Acquisition Subsystem — requisitos de arquitectura

**Estado:** requisitos pendientes de cierre; no existe BOM ni SKU aprobado.  
**Regla de diseño:** requisito y mapa de puntos primero; selección de instrumento/componente después.

NMY-PA-001 está retirado. No se reutilizan sus circuitos, PCB, firmware, microcontrolador, aislamiento, topología ni componentes. Este documento define el nuevo subsistema de medición/adquisición de forma independiente y neutral respecto del fabricante.

## 1. Objetivo

Adquirir magnitudes eléctricas y la temperatura local del módulo cuando el experimento lo requiera, con escalas, incertidumbre, timestamps, calidad, calibración y diagnóstico. Las covariables meteorológicas se obtienen digitalmente en el primer demostrador; la estación ambiental local queda diferida. El subsistema puede combinar instrumentos comerciales, transductores, sensores, módulos DAQ, sincronización y accesorios adecuados a su función.

## 2. Mapa de puntos que debe cerrarse

| Punto | Magnitudes previstas | Rango que debe determinarse a partir de |
|---|---|---|
| PV DC | Vdc, Idc, Pdc, Wh; irradiancia y temperatura si el modelo lo requiere | Voc en frío, Isc, límite MPPT y cantidad de strings |
| BESS DC | Vbat, Ibat bidireccional, Pbat, Ah/Wh y temperatura | Tensión/corriente máxima de carga/descarga y transitorios |
| PCS AC | Vrms, Irms por fase, P, Q, S, PF, frecuencia, Wh/varh y estado | Fases, tensión/corriente nominal, overload e inrush |
| PCC/grid | V/I por fase, import/export, P/Q/S/PF/f y energía | Sólo perfil conectado a red; topología PCC y rating |
| Load feeders | V/I/P/Q/S/PF/Wh, estado y eventos de actuación | Protección de circuito, tipo de carga y simultaneidad |
| Señales BMS | SOC/SOH expuestos, tensión min/max de celda, temperatura, límites y faults | Protocolo, firmware y mapa OEM |
| Clima externo | GHI (`shortwave_radiation`) de fuente satelital; temperatura 2 m, RH 2 m, nubosidad y viento desde NWP/reanálisis | Coordenadas reales del sitio, modelo/fuente, resolución, latencia, horizonte y licencia |
| Temperatura de módulo | Temperatura posterior de backsheet, opcional DS18B20 | Necesidad de calibración térmica del modelo FV, montaje y contacto térmico |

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


## 2.1 Fuentes meteorológicas digitales — decisión para NG-DEMO-165

- Diferir inicialmente la estación local de temperatura ambiente, humedad, anemómetro y piranómetro.
- Utilizar Open-Meteo Satellite Radiation para GHI satelital como estimación externa (`provenance=ESTIMATED`); no clasificarla como medición local ni como potencia FV.
- Utilizar productos de pronóstico/reanálisis para temperatura del aire, humedad, nubosidad y viento (`provenance=FORECAST` o la procedencia definida por el dataset). Estas variables no son todas observaciones de satélite.
- Mantener estos datos en un flujo de covariables meteorológicas separado de MeasurementEvent/Edge MQTT. No duplicar GHI estimado como sensor MEDIDO.
- No solicitar GTI (irradiancia en plano del módulo) hasta verificar inclinación, azimut y horizonte del panel.
- El DS18B20 opcional mide temperatura posterior del módulo, no temperatura ambiente. Puede permanecer en la primera placa embebida por su bajo coste y utilidad en validación térmica.
- Las mediciones eléctricas locales PV Vdc/Idc/Pdc/Wh continúan siendo necesarias para validar generación real y errores del modelo. Los datos externos no sustituyen esa referencia.
- La API satelital específica de Open-Meteo exige plan Professional o superior; Standard no la incluye. Professional anuncia 5 millones de llamadas mensuales. El precio monetario no aparece públicamente y requiere cotización. El Forecast API free/open-access puede utilizarse para pruebas no comerciales dentro de sus límites (10.000 llamadas/día y 300.000/mes). Hasta contratar GHI satelital, ejecutar el adaptador en modo --skip-satellite.
