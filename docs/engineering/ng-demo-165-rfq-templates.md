# NG-DEMO-165 — solicitudes de cotización y documentación OEM

Usar estos textos como plantillas. No afirmar compra ni inventar datos faltantes. Adjuntar fotografías de placas y documentos relevantes cuando se tengan.

## 1. Eastron — DCM230 / DCM230-2

**Asunto:** Technical clarification and CAD request — DCM230 DC energy meter for 12.8 V system

Dear Eastron Technical Support,

We are evaluating two DC energy meters for a nominal 12.8 V off-grid photovoltaic battery test bench. We need to resolve a discrepancy between your published documents before placing an order.

Documents:
- 2024 DCM230 Series datasheet: https://www.eastrongroup.com/eastrongroup/2024/08/10/eastrondcm230dinrailmounteddcpowerandenergymetersdatasheet.pdf
- DCM230-2 User Manual V2.0 (2025): https://www.eastron-meters.com/eastron-meters/2025/09/03/dcm230user%C2%A0manual%C2%A0v2.0.pdf

The 2024 DCM230 series datasheet describes standard DCM230-2 as 9–40 V DC auxiliary supply and 5–1000 V DC measurement input. The 2025 DCM230-2 V2.0 user manual lists DCM230-2-150 at 100–1000 V DC and other current-rated models without a voltage range in the model table. The 2024 wiring drawings also appear to swap the labels/terminal arrangements of DCM230-1 and DCM230-2 relative to the ordering table.

Please provide:
1. The exact complete order code(s) for a meter that measures DC voltage starting below 12.8 V and supports the intended low-voltage branch.
2. Written confirmation of the minimum voltage measurement range for that complete code and hardware/firmware revision.
3. Whether voltage, current, power and energy are all measured for that SKU.
4. DC auxiliary input range, consumption, wiring and whether it may be supplied from a 12.8 V LiFePO4 system.
5. Shunt input mV, primary rated current, overload limits and required shunt model for both the PV and battery branch; please do not select the shunts without the branch current limits.
6. Positive-side/negative-side shunt wiring diagrams and terminal pinout.
7. The exact Modbus RTU register map for that SKU, with scaling, signedness, word/byte order, baud/parity defaults and firmware dependency.
8. Dimensioned mechanical drawing and STEP/IGES, or a direct official CAD download.
9. CAD use/redistribution terms and current lead time/quotation.

Please clearly distinguish the standard DCM230 series, DCM230-1, standard DCM230-2, DCM230-2-150/200/300 etc., and separately certified DCM230-2 MID/ETL variants. Confirm which exact full order code has a 5V minimum measured DC voltage, which has the 9–40V DC auxiliary, the correct terminal wiring (the 2024 diagram appears label-reversed), and provide the corrected wiring drawing. We will not accept a generic family answer.

Best regards,
Nomoyra Grid Twin — NG-DEMO-165

## 2. EPEVER / REGE IMPORT SAC — MPPT e inversor

**Asunto:** Cotización técnica, CAD y protocolos — XTRA2210N-XDS2 e IP500-12-Plus

Solicitamos confirmar disponibilidad y cotizar los modelos exactos siguientes:
- 1 × EPEVER XTRA2210N-XDS2, 20 A.
- 1 × EPEVER IP500-12-Plus, entrada 12 V DC, salida 220/230 V AC.

Antes de emitir orden de compra, confirmar:
1. Código de modelo completo, revisión hardware/firmware y país/variante de salida AC.
2. Stock real, precio con IGV, garantía, fecha de entrega, factura y origen.
3. Datasheets/manuales vigentes del SKU exacto.
4. Archivos STEP/IGES y drawings dimensionales (envolvente, agujeros, montaje, terminales, pantalla, ventilador y conectores).
5. Mapa Modbus RTU del XTRA2210N-XDS2 (función/dirección, escalas, unidades, signedness/endian, defaults, tiempo de respuesta).
6. Protocolo y tabla de registros oficial para el IP500-12-Plus; el manual V2.1 consultado muestra puerto RJ45 RS485 y pinout, pero no publica una tabla de registros.
7. Confirmación de aislamiento galvánico de la interfaz RS485 del inversor y especificación de pines RJ45, especialmente pines 1/2 que el manual etiqueta 5 V DC.
8. Perfil de carga LiFePO4 compatible con la batería LiTech LP12100GB001 y límites que deben configurarse.

No enviar sustitutos de otros modelos IP500, XTRA o sufijos sin indicarlo y documentar sus diferencias.

## 3. LiTech Power — LP12100GB001

**Asunto:** Datasheet revision, 3D CAD and BMS communication map — LP12100GB001

Please provide for exact part number LP12100GB001:
1. Latest full datasheet and revision, complete electrical characteristics, temperature/charge limits, continuous/peak current and BMS protection thresholds.
2. STEP/IGES and dimensioned mechanical drawing, including M8 terminal position, enclosure, mounting and communication connector.
3. BMS manufacturer/model/revision, wiring and pinout for CAN, RS485, UART and Bluetooth interfaces.
4. Exact communication protocol/register map (or CAN DBC) for this battery/BMS variant, baud rate, address and access policy.
5. Approved charging voltage/current profile for the exact pack and compatibility statement for the EPEVER XTRA2210N-XDS2.
6. Certifications/test reports, warranty, production date/batch traceability, quotation and export/shipping conditions.
7. CAD use/redistribution permissions.

Please confirm whether these communication options are standard in LP12100GB001 or depend on the configured BMS variant.

## 4. CSUN / Red Solar — módulo CSUN165-36M

**Asunto:** Confirmación de revisión y CAD — panel CSUN165-36M

Solicito confirmar si el modelo exacto CSUN165-36M corresponde a un panel de 165 W y remitir:
1. Datasheet OEM de la revisión del panel y serial correspondiente.
2. Tabla STC y coeficientes térmicos: Pmax, Vmp, Imp, Voc, Isc, tolerancia, NOCT si existe, límites de sistema y fusible serie máximo.
3. Drawing dimensional de marco, espesor, taladros, caja de conexiones, cables y conectores.
4. STEP/IGES o CAD autorizado y términos de redistribución.
5. Fecha/año/lote y etiqueta de trazabilidad.

Disponemos de un panel físico; adjuntaremos fotografías de sus etiquetas para evitar confundir revisiones.

## 5. Villacontrol / DELCOMP — fabricación PCB (no fabricar todavía)

**Asunto:** Consulta de capacidad y pre-cotización — prototipo de DAQ industrial USB/RS485

Estamos preparando un dispositivo de adquisición con ESP32-S3, puertos RS485 aislados, USB-C y entradas de sensor. Aún no se ha liberado el esquemático/PCB; no cotizarlo como diseño final.

Solicitamos confirmar:
1. Capacidad de fabricación FR-4, número de capas, espesores, cobre, máscara, acabado y tolerancias.
2. Ensamble SMD/THT, pitch mínimo, componentes por cara, inspección y pruebas eléctricas.
3. Capacidad de aprovisionamiento MPN exacto, trazabilidad, sustituciones autorizadas y control de obsolescencia.
4. Entregables que exigen para cotizar: Gerber/ODB++, drill, stack-up, BOM con MPN y alternativos aprobados, CPL/Pick & Place, stencil, STEP y criterios de prueba.
5. DFM antes de fabricación, NRE, cantidad mínima, plazo, garantías y costo separado de fabricación/ensamble/programación.
6. Capacidad de montar componentes con requisitos de aislamiento y distancias especiales; esto queda sujeto a revisión del diseño y no se delega al proveedor sin aprobación.

No iniciar producción hasta recibir un paquete de fabricación releaseado y firmado por el responsable de diseño.

## 6. Proveedor de tablero / materiales eléctricos

Solicitar cotización únicamente después del unifilar/layout aprobado:
- Envolvente con dimensiones y grado IP calculados.
- Riel DIN TS35, backplate, borneras, puentes, topes, cubiertas y ductos.
- Portafusibles, seccionadores, protecciones DC PV y batería, protección AC, barra PE y accesorios.
- Shunt exacto del medidor y accesorios de montaje.
- Prensaestopas, conectores, ferrules, terminales, cables y etiquetado con MPN y ratings.
Exigir marca/fabricante, datasheet, curva/ratings, certificaciones aplicables, lote, disponibilidad, IGV y condiciones de garantía. No aceptar “equivalente” sin revisión del ingeniero eléctrico.


### Document-control note — Eastron
The 2024 DCM230 datasheet is internally inconsistent: its ordering-options table says DCM230-1 has 85–276VAC auxiliary and DCM230-2 has 9–40VDC auxiliary, but the page-2 wiring diagrams label a DC auxiliary next to DCM230-1 and AC L/N terminals next to DCM230-2, opposite to the table. Eastron must explicitly confirm/correct the wiring diagram as well as the exact order-code range. Do not wire from that drawing until corrected.
