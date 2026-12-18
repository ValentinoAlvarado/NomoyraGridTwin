# NG-DEMO-165 — cierre técnico de activos, CAD abierto y arquitectura del gemelo

**Fecha de revisión:** 2026-11-29  
**Estado:** baseline de ingeniería en desarrollo; no es diseño eléctrico aprobado ni commissioning físico.  
**Rama:** `feature/architecture-baseline-v0.2`

## 1. Decisión ejecutiva

El objetivo no es reemplazar el equipo físico por cajas genéricas. Cada activo debe terminar con geometría rastreable, estructura semántica, interfaces, comportamiento, señales y evidencia de validación.

La adquisición geométrica seguirá esta prioridad:

1. CAD STEP/IGES oficial del fabricante, con revisión y derechos de uso/redistribución comprobados.
2. Modelo CAD público exacto procedente de una biblioteca trazable. Que se pueda descargar no demuestra que sea exacto ni que su licencia permita redistribuirlo.
3. Reconstrucción paramétrica propia a partir de planos acotados oficiales.
4. Reconstrucción medida de la unidad física, con registro de instrumentos, tolerancias y fotografías.
5. Placeholder conceptual sólo durante el layout inicial; nunca como activo terminado.

No se declarará que existe CAD oficial cuando sólo exista un modelo de comunidad, un dibujo 2D o un bloque de envolvente.

## 2. Estado de variante del medidor DC: Eastron DCM230 — HOLD

No se debe concluir que todos los DCM230-2 son incompatibles ni que todos son compatibles con 12,8 V. Hay dos documentos OEM con diferencias relevantes para códigos de modelo específicos.

**Ficha de serie 2024:** https://www.eastrongroup.com/eastrongroup/2024/08/10/eastrondcm230dinrailmounteddcpowerandenergymetersdatasheet.pdf
- DCM230-2 estándar: fuente auxiliar 9–40 V DC.
- Rango de medida de tensión: 5–1000 V, 5–600 V o 5–300 V DC.
- Shunts 75/60/45 mV; Modbus RTU por RS485.
- Envolvente catalogada: 100 mm alto × 36 mm ancho × 63 mm profundidad.
- Atención: el propio bloque de diagramas de cableado parece intercambiar las etiquetas DCM230-1 y DCM230-2 respecto a su tabla de opciones. Confirmar terminales y wiring diagram corregidos con el fabricante antes de cablear.

**Manual DCM230-2 V2.0, 2025:** https://www.eastron-meters.com/eastron-meters/2025/09/03/dcm230user%C2%A0manual%C2%A0v2.0.pdf
- Lista DCM230-2-150 (150 A/75 mV) con tensión de 100–1000 V DC.
- Otras variantes de corriente listadas no muestran rango de tensión en la tabla.
- Especificación general indica mínimo 100 V DC y auxiliar 9–40 V DC.

Por tanto, se mantiene `HOLD_OEM_VARIANT_RECONCILIATION_REQUIRED`. El DCM230-2 estándar de la ficha de 2024 es un candidato técnicamente posible para el bus de 12,8 V; el modelo específico DCM230-2-150 del manual 2025 no sirve para medida de tensión a 12,8 V. No emitir orden hasta que Eastron relacione código completo, revisión, rango, auxiliar, shunt y mapa Modbus.

Preguntas obligatorias a Eastron:
1. Código de pedido completo para la variante DCM230-2 de la ficha 2024 que mida tensión desde 5 V DC.
2. Confirmación escrita de que el SKU seleccionado mide la tensión real de la rama en todo su rango de trabajo, incluidas condiciones de batería baja.
3. Auxiliar 9–40 V DC y conexión correcta; confirmar si el cableado de auxiliar en el plano 2024 está etiquetado erróneamente.
4. Shunt exacto en mV y amperios primarios para cada rama, sobrecarga, polaridad y conexión.
5. Modbus register map y parámetros de comunicación para ese código y firmware.
6. STEP/IGES o plano dimensionado corregido y licencia de uso.

El bloque de adquisición permanece en HOLD. No usar el manual de DCM230-2-150 para programar otro order code; tampoco cablear a partir del dibujo de cableado 2024 antes de la confirmación OEM.

## 3. Inventario de activos y estado de adquisición

La matriz `asset_acquisition_matrix.json` es el registro controlado de activo, CAD, procedencia, licencia, geometría, interfaces y bloqueos.

| Activo | Estado real | Siguiente acción |
|---|---|---|
| CSUN165-36M | La geometría anterior procede de catálogo secundario; no se ha verificado el SKU/placa real | Fotografiar placa y etiquetas, obtener datasheet de esa revisión, solicitar STEP/IGES; luego reconstruir marco, vidrio, caja de conexiones, cables y taladros |
| EPEVER XTRA2210N-XDS2 | Envolvente basada en tabla OEM de la familia XTRA; falta verificar sufijo | Solicitar STEP y plano acotado del modelo exacto; reconstrucción paramétrica si no existe |
| LiTech LP12100GB001 | Fabricante publica 12,8 V, 100 Ah, 10–14,6 V y envolvente 282 × 225 × 225 mm; anuncia interfaces de comunicación, sin mapa de registros verificado | Solicitar STEP, plano de terminales M8, manual BMS de variante y mapa CAN/Modbus exacto |
| EPEVER IP500-12-Plus | Envolvente de manual; no se ha validado protocolo de lectura | Solicitar STEP, plano de conectores y manual de comunicaciones/mapa de registros del sufijo exacto |
| Eastron DCM230-2 ×2 | Rechazados para medida de tensión en 12,8 V; no usar en BOM activa | Mantener sólo como referencia excluida; sustituir en el diseño por DCM230 |
| Eastron DCM230 ×2 | Candidato técnicamente compatible con 12,8 V por rango 5–1000 V; geometría de catálogo | Confirmar shunts, aux supply, código de pedido, plano de dimensiones y mapa Modbus |
| Eastron SDM120-M MID | Envolvente de familia; revisión exacta pendiente | Obtener order code MID y su dibujo dimensional/manual/protocolo exactos |
| NG-DAQ-S3-R1 | PCB conceptual no congelada; STEP oficial disponible para el módulo ESP32-S3-WROOM-1, no para la placa propia | Cerrar arquitectura eléctrica, esquemático, pin map, aislamiento, ERC/DRC, PCB y footprints; exportar STEP desde KiCad |
| Banco de cargas AC | No existe BOM ni potencia escalonada aprobada | Definir escalones, rating continuo/intermitente, protección, ventilación, guardas y límites térmicos antes del CAD |
| Estructura del banco | Incompleta | Modelar riel DIN, placa, soportes, fijaciones, canaletas, prensaestopas, bornes, cableado, radios de curvatura, protecciones, cubiertas y zonas de acceso sólo desde layout revisado |

**Importante:** no se ha confirmado en la búsqueda pública un STEP oficial exacto para CSUN165-36M, los dos equipos EPEVER concretos, LiTech LP12100GB001, SDM120-M MID o el conjunto de hardware NG-DAQ. Esto significa “no localizado/validado públicamente en esta revisión”, no que el fabricante carezca de él. La solicitud OEM es la siguiente acción; la reconstrucción paramétrica será el camino alternativo.

## 4. Reutilización de herramientas existentes (no crear otro convertidor)

### CAD mecánico: FreeCAD

Usar FreeCAD para reconstrucciones paramétricas basadas en planos, ensamblajes auxiliares y exportación STEP. Es preferible a modelar la geometría de fabricante directamente en primitivas USD. Conservar el archivo fuente editable (FCStd) y generar STEP como intercambio.

- [FreeCAD](https://www.freecad.org/)
- [Importación STEP/IGES en FreeCAD](https://github.com/FreeCAD/FreeCAD-documentation/blob/main/wiki/Part_Import.md)

### Conversión y validación CAD → OpenUSD: NVIDIA AIF Pipeline Samples

Reutilizar el pipeline de NVIDIA: conversión CAD, validación, optimización, aplicación de metadatos y definición de connection points. Incluye flujos GUI y CLI/batch. No crear un conversor STEP→USD propio antes de probar este pipeline y comprobar qué extensiones/licencias están disponibles en el runtime instalado.

- [CAD-to-USD workflow](https://nvidia-omniverse.github.io/aif-pipeline-samples/get-started/cad-to-usd-workflow.html)
- [Repositorio AIF Pipeline Samples](https://github.com/NVIDIA-Omniverse/aif-pipeline-samples)

### Electrónica y geometría de PCB: KiCad

Usar bibliotecas oficiales KiCad para símbolos, footprints y modelos 3D de componentes cuando existan. Montar el STEP OEM del módulo ESP32-S3-WROOM-1 en el footprint; los modelos de IC/conectores deben corresponder al MPN exacto. El STEP de la PCB NG-DAQ sólo se genera después de cerrar layout y DRC.

- [Bibliotecas KiCad](https://www.kicad.org/libraries/download/)
- [Librería oficial de modelos 3D](https://gitlab.com/kicad/libraries/kicad-packages3D)

### Modelos energéticos: pvlib

Evaluar pvlib como biblioteca física de referencia para posición solar, irradiancia, temperatura y conversión PV. No sustituir automáticamente el modelo FV existente: primero benchmark con mismos inputs, unidades, orientación, pérdidas y datos medidos; evitar leakage temporal en cualquier comparación predictiva.

- [pvlib documentation](https://pvlib-python.readthedocs.io/en/stable/)
- [pvlib repository](https://github.com/pvlib/pvlib-python)

### EMS: OpenEMS y LibreSolar (referencia, no sustitución automática)

OpenEMS es una plataforma modular abierta para monitorización/control e integración de almacenamiento y renovables. Evaluar sus patrones de componentes y drivers frente al Twin Core actual; no reemplazar la arquitectura Nomoyra sin gap analysis.

LibreSolar publica diseños electrónicos y firmware de controladores solares/BMS abiertos. Son referencias reutilizables para estudiar hardware, firmware y comunicaciones; no son drop-in replacement del XTRA2210N-XDS2 instalado. El MPPT 2420 HC se documenta como prototipo en desarrollo/evaluación, por lo que no se debe tratar como producto equivalente validado.

- [OpenEMS docs](https://docs.openems.io/)
- [LibreSolar MPPT 2420 HC](https://github.com/LibreSolar/mppt-2420-hc)
- [Estado del MPPT 2420 HC](https://libre.solar/hardware/mppt-2420-hc.html)

## 5. Modelo semántico y digital thread

Mantener responsabilidades separadas:
- **PostgreSQL / Platform API:** fuente de verdad para identidad operativa, tenancy, eventos, timestamps, calidad y procedencia.
- **AAS:** capa interoperable de datos técnicos, placa de características, estructura, interfaz y referencias a modelos/documentos.
- **OpenUSD:** escena/ensamblaje visual y semántico, connection points y representación interactiva.
- **Twin Core:** estados derivados, balances, modelos y estimaciones.
- **Edge Runtime:** adquisición, buffering, secuencia y publicación de datos normalizados.

Evaluar los submodel templates IDTA para no inventar estructuras semánticas:
- IDTA 02003 Technical Data.
- IDTA 02005 Provision of Simulation Models.
- IDTA 02006 Digital Nameplate.
- IDTA 02008 Time Series Data.
- IDTA 02011 Hierarchical Structures/BOM.

No replicar series temporales completas dentro del AAS si la fuente de verdad y almacenamiento eficiente ya están en PostgreSQL; usar referencias externas y semántica IDTA cuando corresponda.

- [Catálogo oficial IDTA de submodel templates](https://industrialdigitaltwin.org/en/content-hub/submodels)

## 6. Interfaz física y adquisición

No congelar el diseño NG-DAQ-S3-R1 hasta resolver con datos OEM:
- cuántos segmentos RS485 realmente se necesitan;
- qué dispositivos son Modbus RTU estándar, qué dispositivos usan protocolo propietario y qué equipos exponen sólo un puerto de servicio;
- baud rate/paridad/dirección para cada instrumento;
- polaridad, aislamiento galvánico, referencia de tierra, terminación y bias de cada bus;
- número de canales y shunt/sensor por punto de medición;
- límites, precisión, ancho de banda y frecuencia de muestreo.

Dos DCM230 pueden compartir un bus RS485 multi-drop sólo después de confirmar configuración de direcciones, velocidad, paridad y el manual de DCM230. No compartir segmentos ni asignar addresses por suposición. El manual DCM230-2 no es fuente válida para programar DCM230.

BMS LiTech: el fabricante anuncia CANBus, Modbus RS485/232, UART y Bluetooth, pero eso no proporciona automáticamente el register map de la variante comprada. Inversor EPEVER: RS485 no demuestra por sí mismo que disponga de Modbus abierto. El driver se implementa únicamente tras obtener el mapa OEM correcto.

## 7. Arquitectura del gemelo: definición de completitud

Un activo no es “completo” por mostrar una malla. Para alcanzar aceptación del gemelo, cada activo necesita:

1. **Geometría:** CAD OEM o reconstrucción paramétrica/medida con dimensiones, tolerancias y procedencia.
2. **Ensamblaje:** fijaciones, terminales, conectores, montaje, zonas de acceso, cableado y conexiones.
3. **Semántica:** assetKey estable, manufacturer/model/revision, datos técnicos, BOM e interfaces.
4. **Puertos:** puertos eléctricos/termales/datos con posición, orientación, tipo y relación topológica.
5. **Modelo:** modelo físico/de comportamiento adecuado a la función del equipo y límites documentados.
6. **Telemetría:** señal vinculada a Device/Signal, unidad, escala, signo, timestamp, calidad, procedencia y frecuencia.
7. **Sincronización:** al menos un recorrido real Edge → API → PostgreSQL → Twin Core → Kit/React verificable.
8. **Validación:** comparación contra instrumento de referencia, datos de laboratorio, simulación o evidencia de inspección, según aplique.
9. **Trazabilidad:** fuente, revisión, checksum del fichero CAD, derechos de uso, fecha y responsable de aprobación.

### Niveles que no deben confundirse

- **L0 — Geométrico:** geometría y disposición verificadas; puede ser estático.
- **L1 — Conectado:** telemetría real y sincronización temporal/calidad/procedencia.
- **L2 — Modelado:** balance/modelo físico validado contra datos.
- **L3 — Predictivo:** estimación y predicción validadas fuera de muestra.
- **L4 — Control supervisado:** mando con permisos, límites, enclavamientos, ACK, feedback, fallback y HIL/FAT/SAT.

El blockout actual sigue siendo L0 conceptual, no un gemelo L1. La aceptación de control L4 no está en alcance hasta completar validación física y de seguridad.

## 8. Orden de trabajo obligatorio

1. Congelar la lista de equipos exactos y SKU; corregir DCM230-2 por DCM230 en el diseño.
2. Obtener documentos OEM exactos: manual, datasheet, plano mecánico, comunicaciones y register map.
3. Emitir solicitudes STEP/IGES a fabricantes y distribuidores; registrar fecha, revisión y condiciones de uso.
4. Modelar en FreeCAD las piezas no disponibles usando planos OEM; documentar desviación y tolerancias.
5. Modelar panel (marco/celda/caja), terminales, tapas, rieles, soportes, shunts, protecciones, canaletas y cableado; no sólo las envolventes.
6. Diseñar NG-DAQ en KiCad; exportar STEP y lista de componentes con MPN exactos.
7. Convertir CAD a USD con AIF Pipeline, validar unidades, jerarquía, metadata y connection points.
8. Crear ensamblaje NG-DEMO-165 sin reemplazar la escena base Nomoyra ni romper assetKeys/prim paths controlados.
9. Cerrar unifilar, Measurement Point Schedule, BOM, protección y layout con revisión de ingeniería.
10. Implementar drivers sólo con documentos OEM verificados; integrar el primer canal real y probar extremo a extremo.
11. Calibrar/contrastar, registrar evidencia y elevar madurez por activo; no por el aspecto de la escena.

## 9. Fuera de alcance y seguridad

Este documento no autoriza compra, cableado ni puesta en tensión. No determina fusibles, secciones de conductor, desconectadores, polaridad final, puesta a tierra, ventilación ni protección contra incendio. Deben derivarse del unifilar, de los manuales de los equipos y de una revisión por personal competente.

El BMS, MPPT e inversor conservan sus protecciones internas y la autoridad local. Nomoyra no las reemplaza. Ningún dashboard, USD stage, MQTT topic o React client puede actuar como ruta directa a un actuador. Los comandos físicos siguen deshabilitados hasta validar protocolos OEM, RBAC, límites, interlocks, expiración, secuencia, ACK, feedback y HIL/FAT/SAT.

## 10. Criterio de salida de esta fase

Esta fase queda cerrada como **plan de adquisición y arquitectura**, no como gemelo físico completo. La fase siguiente sólo puede etiquetar activos como terminados cuando los nueve requisitos de la sección 7 tengan evidencia. Los bloqueos abiertos se mantienen visibles en la matriz, no se esconden con geometría ficticia.
