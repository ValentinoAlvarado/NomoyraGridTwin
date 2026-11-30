# NG-DEMO-165 — flujo CAD, OpenUSD y gemelo digital

Estado: guía de implementación de geometría L0 y futura sincronización L1+.  
Paquete inicial: assets/digital-twin/ng-demo-165/

## 1. Qué significa construir el gemelo digital

Separar cuatro entregables que no son equivalentes:

1. CAD del componente: geometría del fabricante o reconstrucción paramétrica con dimensiones verificadas.
2. Ensamblaje: ubicación, fijaciones, bornes, cableado, conectores y zonas de seguridad.
3. USD semántico: jerarquía, identidad de activo, relaciones, puertos y metadatos.
4. Gemelo sincronizado: atributos USD alimentados por telemetría/API, con timestamp, calidad, unidad y procedencia.

Una escena 3D estática es sólo L0 geométrico. No es un gemelo sincronizado.

## 2. Entregables iniciales del repositorio

- assets/digital-twin/ng-demo-165/ng_demo_165_blockout_v001.usda: escena OpenUSD de envolventes visuales.
- assets/digital-twin/ng-demo-165/asset_manifest.json: lista de activos, dimensiones, fuentes y madurez geométrica.
- assets/digital-twin/ng-demo-165/README.md: instrucciones y advertencias.

La escena es independiente de assets/scenes/nomoyra_grid_twin_v001.usda. Ambos stages usan centimetros (metersPerUnit=0.01) y eje Y-up. No sobrescribir la escena original.

## 3. Herramientas

CAD mecánico:
- Preferencia: Siemens NX si hay licencia educativa/legal disponible.
- Alternativa: Fusion 360.
- ECAD de NG-DAQ: KiCad; montar footprints 3D y exportar STEP del PCB terminado.
- Esquemas eléctricos: QElectroTech provisional; EPLAN sólo si existe licencia educativa válida.

Conversión a OpenUSD:
1. Abrir NVIDIA USD Composer.
2. File → Import y elegir STEP/IGES, o usar Convert to USD desde Content Browser.
3. Preservar jerarquía y metadatos útiles.
4. Separar carcasa, tapas, terminales, conectores, soportes y puntos de montaje.
5. Guardar USD reusable por activo.
6. Optimizar mallas sólo después de conservar la versión de ingeniería de mayor fidelidad.
7. Crear el ensamblaje del sitio con references/payloads a los assets.

Guía NVIDIA CAD-to-USD: https://github.com/NVIDIA-Omniverse/aif-pipeline-samples/blob/main/docs/get-started/cad-to-usd-workflow.md

## 4. Modelado de cada componente

| Activo | Ruta recomendada | Madurez actual |
|---|---|---|
| CSUN165-36M | Verificar medidas en etiqueta/datasheet; modelar marco, vidrio, backsheet y junction box como piezas separadas; solicitar CAD al fabricante | Dimensiones del blockout basadas en referencia secundaria; falta verificar unidad real |
| EPEVER XTRA2210N-XDS2 | Solicitar STEP/IGES; si no existe, carcasa, pantalla, tapa y bornes desde plano mecánico oficial | Envolvente dimensional, no CAD de fabricante |
| LiTech LP12100GB001 | Solicitar STEP/IGES de carcasa, terminales M8 y conectores; temporalmente caja paramétrica 282x225x225 mm | Dimensiones publicadas, CAD pendiente |
| EPEVER IP500-12-Plus | Usar manual mecánico para envolvente/agujeros; solicitar CAD y confirmar sufijo regional/terminales | Envolvente dimensional |
| Eastron DCM230-2 (2 previstos) | Modelo DIN con frontal/LCD, terminales, tapas y enganche DIN desde plano oficial | Envolvente del dibujo |
| Eastron SDM120-M MID | Confirmar código de pedido, revisión y plano acotado; no asumir que coincide con SDM120 non-MID | Dimensión de catálogo provisional |
| NG-DAQ-S3-R1 | Esquemático KiCad; montar STEP del ESP32-S3, ISOW1412, USB-C, borneras, fuente y protecciones; luego exportar PCB STEP | El cubo es un placeholder; la PCB no está congelada |
| Banco de cargas | Modelar sólo tras elegir resistencia, ratings, disipación, ventilación y carcasa | Placeholder conceptual |

### Descarga CAD oficial de Espressif

Espressif publica un STEP del ESP32-S3-WROOM-1 (módulo 18 x 25,5 x 3,1 mm). En la ficha, descargar “ESP32-S3-WROOM-1 3D Model.STEP”:
https://www.espressif.com/en/products/modules/esp32/esp32-s3-wroom-1

Ese archivo representa el módulo, no la DevKitC ni la PCB completa NG-DAQ.

### Fuentes de dimensiones y fichas de fabricante

- EPEVER XTRA N manual/dimensiones: https://www.epever.com/upload/file/1811/XTRA-SMS-EL-V1.3.pdf
- EPEVER IPower-Plus manual: https://www.epever.com/upload/file/2108/IPower-Plus-Manual-EN-V2.1.pdf
- LiTech LP12100GB001: https://litechpower.com/product/litech-power-lifepo4-12v-12-8v-100ah-floor-scrubber-battery-lp12100gb001/
- Eastron DCM230: https://www.eastrongroup.com/product/dc-energy-meter/din-rail-single-load-dc-energy-meter-51000v-dc-rs485-modbus-dlt645.html
- Eastron SDM120-M MID: https://www.eastrongroup.com/product/ev-charging-metering/mid-din-rail-single-phase-multifunction-ev-charger-meter.html
- TI ISOW1412 (data sheet, package): https://www.ti.com/product/ISOW1412

No se ha encontrado un STEP oficial público para todos estos equipos. Si el fabricante lo entrega, registrar versión, URL, licencia y fecha; de lo contrario, construir geometría paramétrica desde dibujo acotado y marcarla como reconstruction, no manufacturer CAD.

## 5. PCB NG-DAQ-S3-R1

La PCB personalizada no debe tratarse como DevKit + módulos soldados. Congelar antes:
- ESP32-S3-WROOM-1-N16R8, antena keep-out y USB nativo/USB-UART según arquitectura;
- esquemático, UART/GPIO y pin map;
- tres interfaces RS485 aisladas y dominios de aislamiento;
- fuente DC/DC, protección inversa, TVS, ESD y disipación;
- USB-C, BOOT/RESET y programación;
- creepage/clearance, barreras y conectores;
- outline, montaje y altura total.

Luego ERC, placement/routing, DRC, revisión DFM y export STEP. No fabricar hasta aprobar esquemático, layout, aislamiento y revisión electrónica. El STEP oficial del módulo ESP32 se monta en el footprint ECAD.

## 6. Jerarquía USD estable

Mantener prim paths predecibles:

/World/Site_NG_DEMO_165/PhysicalSystem/PV_Array/PV_Module_001
/World/Site_NG_DEMO_165/PhysicalSystem/MPPT_001
/World/Site_NG_DEMO_165/PhysicalSystem/Battery_001/BMS_Interface
/World/Site_NG_DEMO_165/PhysicalSystem/Inverter_001
/World/Site_NG_DEMO_165/PhysicalSystem/LoadBank_001
/World/Site_NG_DEMO_165/Instrumentation/DCMeter_PV_001
/World/Site_NG_DEMO_165/Instrumentation/DCMeter_Battery_001
/World/Site_NG_DEMO_165/Instrumentation/ACMeter_001
/World/Site_NG_DEMO_165/Instrumentation/DAQ_NG_DAQ_S3_R1
/World/Site_NG_DEMO_165/Connectivity

Cada activo mantiene:
- assetKey local estable;
- assetId con UUID real sólo tras registro en Platform API;
- fabricante, modelo, revisión;
- geometryStatus: manufacturer_cad, verified_parametric, measured_reconstruction o envelope_proxy;
- signal bindings y puertos/conectores con nombre y sistema de coordenadas.

No inventar UUIDs. UNREGISTERED es un placeholder no operativo.

## 7. Identidad y sincronización de telemetría

PostgreSQL/Platform API es fuente de verdad de identidad y datos; la escena USD es representación.

Bindings previstos:
- PV: GHI forecast/satellite como covariable con procedencia diferenciada, backsheet temperature, Vdc, Idc, Pdc, Wh.
- MPPT: tensión/corriente/potencia FV, tensión/corriente de batería, estado de carga y alarmas disponibles.
- Battery/BMS: V, A, W, SOC/SOH sólo si el BMS los publica y el método está documentado, temperatura y alarmas.
- Inverter: DC input, AC output, frecuencia, potencia y fallos que realmente publique el protocolo.
- Meters: V/A/W/Wh y PF/Hz cuando aplique.
- DAQ: estado de puerto, secuencia, frames, latencia, calidad y watchdog.

Cada valor visible debe incluir unidad, timestamp, calidad y procedencia. No representar forecast/estimated como medición física.

La futura Kit Extension será de lectura: consumirá un API/event stream autenticado de Platform API/Twin Core y actualizará una session/state layer USD. No reescribir geometría ni serializar el stage cada segundo. React/Omniverse no acceden directamente a actuadores. El command plane sigue separado y supervisado.

## 8. Secuencia de trabajo

1. Abrir el USD blockout y confirmar unidades/escala.
2. Obtener manuales/datasheets exactos y pedir STEP a proveedores.
3. Sustituir prims proxy uno por uno sin cambiar paths ni assetKeys.
4. Modelar banco, rack, DIN rail, soportes y rutas desde dimensiones verificadas.
5. Diseñar NG-DAQ en KiCad después del esquemático.
6. Cerrar unifilar y Measurement Point Schedule antes del diseño físico final.
7. Registrar Site/Asset/Device/Signal con UUID reales.
8. Implementar una Kit Extension de solo lectura y validar un canal real con timestamp/calidad/procedencia.
9. Añadir el resto de señales y modelos cuando estén validados.

## 9. Criterios de aceptación

- Ningún proxy se etiqueta como CAD del fabricante.
- Cada dimensión se traza a fuente o queda marcada pendiente.
- No aprobar carcasa física sin planos, SLD, protecciones, separación, ventilación y revisión eléctrica.
- La escala USD se mantiene coherente y se verifica al componer layers.
- Los prim paths y assetKeys son estables.
- La UI presenta calidad, procedencia, unidad y timestamp.
- L0 no se anuncia como L1+ hasta demostrar sincronización real.


## 10. Estado de variante del medidor DC — 2026-11-29

Las dos instancias Eastron dibujadas en el blockout son envolventes históricas. No deben marcarse ni como rechazadas ni como aprobadas hasta reconciliar el código de pedido completo.

- La ficha OEM DCM230 Series de 2024 describe **DCM230-2** con auxiliar 9–40 V DC, rango de medida de 5–1000 / 5–600 / 5–300 V DC, shunt 75/60/45 mV y Modbus RTU.
- El manual OEM DCM230-2 V2.0 de 2025 lista DCM230-2-150 (150 A/75 mV) con rango de 100–1000 V DC y otras variantes de shunt/corriente con rango de tensión no indicado en la tabla de modelos; la especificación general fija mínimo de 100 V DC.

No son documentos intercambiables sin el código de pedido exacto. La selección permanece `HOLD_OEM_VARIANT_RECONCILIATION_REQUIRED`. Eastron debe confirmar por escrito full order code, revisión, tensión DC mínima, auxiliar, shunt, cableado, registro Modbus y plano/STEP. El DCM230-2 estándar descrito en la ficha de 2024 es candidato posible para un bus de 12,8 V; el DCM230-2-150 del manual 2025 no mide tensión en ese nivel según su mínimo publicado.

Fuentes:
- https://www.eastrongroup.com/eastrongroup/2024/08/10/eastrondcm230dinrailmounteddcpowerandenergymetersdatasheet.pdf
- https://www.eastron-meters.com/eastron-meters/2025/09/03/dcm230user%C2%A0manual%C2%A0v2.0.pdf

El manifest, la matriz y USDA mantienen los prims con `activeInSystem=false` y `selectionStatus=HOLD_OEM_VARIANT_RECONCILIATION_REQUIRED`; esto significa que no están comisionados ni autorizados para cableado, no que la familia entera sea técnicamente inválida.

## 11. Reutilización CAD/semántica

La guía de cierre `docs/engineering/ng-demo-165-open-cad-and-twin-closure.md` define el orden OEM STEP/IGES → CAD público exacto con licencia validada → reconstrucción paramétrica desde plano oficial → reconstrucción medida. También define la evaluación de FreeCAD, KiCad, NVIDIA AIF Pipeline Samples, pvlib, OpenEMS, LibreSolar e IDTA AAS submodel templates para reutilizar capacidades existentes en lugar de desarrollar convertidores, bibliotecas o modelos duplicados sin necesidad.
