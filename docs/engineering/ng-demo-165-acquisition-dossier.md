# NG-DEMO-165 — expediente de adquisición y preparación integral del gemelo

**Revisión:** 29 de noviembre de 2026  
**Finalidad:** dejar la adquisición, consultas OEM, proveedores, archivos CAD y requisitos de fabricación organizados para avanzar sin improvisar.  
**Estado:** expediente de precompra; no es orden de compra ni instalación autorizada.

## 1. Resultado de esta revisión

Se ha preparado una matriz con equipos principales, assets CAD, herramientas, proveedores locales, documentos requeridos y bloqueos. El expediente evita tres errores:

1. Comprar un SKU cuyo rango o interfaz no corresponde al bus real.
2. Tratar una geometría genérica o una descarga de comunidad como CAD OEM.
3. Diseñar protecciones, shunts, cableado y gabinete sin unifilar, corrientes de diseño, planos y revisión.

No se han inventado precios o stock. Los proveedores locales se identifican como canales de cotización; el stock de cada modelo debe confirmarse.

## 2. Inventario de equipos y estado de adquisición

| Subsistema | Equipo / cantidad candidata | Datos publicados y estado | Acción antes de compra |
|---|---|---|---|
| Generación PV | 1 × CSUN165-36M | El propietario declara poseerlo. Ficha secundaria Red Solar para CSUN fabricado por CSUN: 165 W, Vmp 18,95 V, Imp 8,71 A, Voc 22,35 V, Isc 9,15 A, 1480×670×35 mm, 12,5 kg. Esa ficha no identifica la revisión del panel físico. | Fotografiar placa, serie, J-box y conectores; confirmar coincidencia con ficha. Solicitar STEP/IGES. |
| Regulador | 1 × EPEVER XTRA2210N-XDS2 | Candidato 20 A, 12/24 V, 260 W PV nominales a 12 V en tabla de familia, RS485. Envolvente 217×158×56,5 mm de familia. | Verificar sufijo/revisión, perfil LiFePO4, plano STEP y mapa Modbus. |
| Almacenamiento | 1 × LiTech LP12100GB001 | Candidato 12,8 V, 100 Ah, 1280 Wh, rango 10–14,6 V, descarga continua 100 A, pico 320 A, terminales M8, 282×225×225 mm, 13 kg. | Datasheet y revisión; modelo BMS; límites de carga; pinout; CAN/Modbus map coincidente; STEP y drawing M8. La página de producto muestra «Disponible para reserva» y $0.00; no es stock ni precio cotizado. |
| Conversión DC/AC | 1 × EPEVER IP500-12-Plus | Candidato 12 VDC, 220/230 VAC, 500 W continuos, 1000 W surge 5 s según tabla OEM. Dimensiones manual 286×163,5×78 mm. | Confirmar sufijo y hardware; STEP; protocolo/register map OEM. No basta con saber que tiene RS485. |
| Medida PV DC | 1 × Eastron DCM230-series | Selección HOLD. Documentos OEM 2024/2025 tienen diferencias de rango para modelos/variantes con nombres cercanos. | Consultar Eastron con ambos documentos; obtener SKU completo y confirmar entrada de tensión inferior al rango operativo real del bus. |
| Medida batería DC | 1 × Eastron DCM230-series | Selección HOLD. Shunt aún sin rating. | Igual que arriba; además dimensionar shunt por corriente, sobrecarga, caída y temperatura. |
| Medida AC | 1 × Eastron SDM120-M MID | 1P2W, 230 V, 100–277 V AC, hasta 45 A directos, Modbus RTU, bidireccional, 18 mm. | Confirmar order code MID, certificado, dimensional drawing, terminales y mapa Modbus. |
| Adquisición embebida | 1 × NG-DAQ-S3-R1 | Diseño Nomoyra aún no congelado. Módulo ESP32-S3-WROOM-1-N16R8 + buses aislados por definir; posible TI ISOW1412. | Diseñar esquema/PCB, ERC/DRC/DFM y revisión. No comprar PCB ensamblada antes de release. |
| Temperatura PV | 1 × sonda DS18B20 | Firmware DS18B20 serial ya existe en el proyecto; confirmar si se reutiliza la sonda existente. | Definir sonda encapsulada, montaje sobre backsheet, cable, sujeción y protección ambiental. |
| Carga AC | 1 × banco de carga resistiva modular | Placeholder; potencia por escalones, disipación y envolvente sin definir. | Definir escalones, servicio continuo, temperatura, ventilación, protección y guardas antes de CAD/compra. |
| Estructura | 1 × conjunto bastidor/placa | No modelado en detalle. | Diseñar riel DIN 35 mm, backplate, soportes, envolvente, cable ducts y mantenimiento. |
| Control PLC | Aplazado | Siemens S7-1200 G2 diferido; no necesario para la primera adquisición. | Primero simular con TIA/PLCSIM si procede; no comprar CPU antes del requisito de control. |

**Propiedad:** sólo el panel se marca como declarado por el propietario. Los demás equipos no deben marcarse como comprados/poseídos hasta inspeccionar físicamente sus placas y números de serie.

## 3. Consulta crítica Eastron — no emitir orden todavía

Hay una discrepancia OEM que impide cerrar el SKU:

- [Ficha de serie DCM230 de 2024](https://www.eastrongroup.com/eastrongroup/2024/08/10/eastrondcm230dinrailmounteddcpowerandenergymetersdatasheet.pdf): el cuadro de opciones dice que DCM230-1 usa auxiliar 85–276 VAC y DCM230-2 usa auxiliar 9–40 VDC; la familia mide desde 5 V DC (opciones 5–300/600/1000 V DC) y usa shunt 75/60/45 mV.
- [Manual DCM230-2 V2.0 de 2025](https://www.eastron-meters.com/eastron-meters/2025/09/03/dcm230user%C2%A0manual%C2%A0v2.0.pdf): lista DCM230-2-150 (150 A/75 mV) con medida 100–1000 V DC y otros modelos actuales de shunt con rango de tensión no indicado; la especificación general dice mínimo 100 V DC.
- Además, el plano de conexiones de la ficha 2024 parece intercambiar las etiquetas de DCM230-1 y DCM230-2: muestra auxiliar DC en un dibujo rotulado DCM230-1 y terminales L/N en otro rotulado DCM230-2, a diferencia de la tabla de pedido.

**Conclusión de ingeniería:** el DCM230-2 estándar descrito en la tabla OEM de 2024 podría ser compatible con el bus de 12,8 V. No se ha identificado el código de pedido que demuestra que esa es la variante ofertada; el DCM230-2-150 del manual 2025 no sirve para medir tensión a 12,8 V. Estado de ambas posiciones: HOLD_OEM_VARIANT_RECONCILIATION_REQUIRED.

Pedir a Eastron respuesta escrita que identifique:
1. Código completo de pedido y revisión del modelo ofertado.
2. Tensión DC mínima medible real para ese código; confirmar medición desde 5 V.
3. Fuente auxiliar exacta y bornes correctos; confirmar/corregir el diagrama 2024.
4. Si ese SKU mide tensión, corriente, potencia y energía o es una variante sólo de corriente.
5. Shunt exacto: 75/60/45 mV y corriente primaria, sobrecarga, polaridad, conexión positiva/negativa.
6. Mapa Modbus que corresponda exactamente al código y firmware, escalas, signedness, endian, baud/parity/address.
7. Plano de dimensiones/STEP y permiso de uso de CAD.
8. Precio unitario, stock real, lead time, garantía, MOQ y costo de envío a Lima.

No comprar ni cablear hasta tener respuesta escrita. La plantilla específica está en el documento de RFQ.

## 4. Lista de materiales de integración mecánica y eléctrica

Esta lista es de categorías obligatorias, no una BOM eléctrica aprobada. El ingeniero debe seleccionar ratings, cantidad y MPN después del unifilar.

### Estructura y montaje
- Riel DIN TS35 (longitud calculada en CAD).
- Backplate aislante/placa de montaje y soportes.
- Envolvente o armario con volumen, grado IP, temperatura y acceso adecuados.
- Bastidor y fijación del panel PV.
- Soportes y tornillería para MPPT, batería, inversor, DAQ y medidores.
- Separadores, cubiertas, protección de bornes y tapas.
- Canaletas, prensaestopas, alivio de tensión y radio de curvatura.
- Etiquetas y marcadores de equipos/cables/terminales.
- Separación de potencia, señal y acceso de mantenimiento.
- Espacios de ventilación y disipación del inversor/banco de cargas.

### Potencia DC
- Desconexión DC lado PV, protección y cableado fotovoltaico seleccionados desde el diagrama.
- Desconexión/fusible principal de batería cerca del borne, soportes y tapa.
- Distribución DC/busbar, terminales y cubiertas.
- Protección de rama de inversor.
- Shunts DC para cada punto de medida si los medidores seleccionados requieren shunt externo.
- Cables DC, terminales de compresión, M8 según borne real, ferrules/terminales, prensado y protección mecánica.
- Sensor/medida de tensión y corriente con rating, precisión y aislamiento apropiados.
- Identificación de polaridad, puntos de prueba y parada de emergencia/aislamiento si lo requiere la evaluación.

### Potencia AC
- Protección en salida de inversor, desconexión, toma/conector y protección diferencial/puesta a tierra según esquema y norma aplicable.
- Medidor SDM120-M MID con conexión 1P2W y configuración de medida apropiada.
- Banco de carga resistivo escalonado, disipadores, ventilación forzada, guardas, sensor térmico y desconexión por sobretemperatura.
- Conectores, cableado, canalización y bornes AC adecuados al circuito real.

### Adquisición y comunicaciones
- PCB NG-DAQ-S3-R1 fabricada y ensamblada tras revisión DFM.
- ESP32-S3-WROOM-1-N16R8; STEP y datasheet OEM.
- Transceptores RS485 aislados y conectores; la cantidad depende del mapa de buses.
- Fuente DC/DC, protección de polaridad, fusible de placa, TVS y ESD definidos en esquema.
- USB-C, circuito de programación/BOOT/RESET, cable USB.
- RS485 twisted pair, blindaje/puesta a tierra, terminaciones y bias donde corresponda.
- CAN si BMS exacto lo requiere; no asumir que la comunicación es RS485.
- DS18B20/probe, cable, montaje térmico y strain relief.
- Etiquetado de puertos y señales.

### Pruebas y validación
- Multímetro True-RMS calibrado y con CAT rating apropiado al punto de medida.
- Pinza amperimétrica DC con rango y precisión adecuados a la rama.
- Analizador/power meter AC para contraste del medidor.
- Termopar o termómetro IR para temperatura del banco de carga, conectores y equipos.
- Fuente/medidor de banco y carga electrónica sólo cuando el rating sea apropiado y se planifique prueba segura.
- Calibraciones/documentación de instrumentos, hoja de resultados y fotos de FAT.

No comprar calibres o ratings “por costumbre”. Los valores exactos necesitan cálculo, placa, manual y revisión de ingeniería.

## 5. Herramientas CAD/software que sí conviene tener

| Herramienta | Uso | Fuente |
|---|---|---|
| FreeCAD 1.1.4 | CAD mecánico paramétrico, reconstrucción desde planos, STEP | https://freecad.github.io/Website/download/ |
| KiCad 10.0.8 | Esquemático, PCB, ERC/DRC, footprints y STEP de placa | https://www.kicad.org/download/windows/ |
| NVIDIA USD Composer | Escena OpenUSD e importación CAD | https://www.nvidia.com/en-us/omniverse/ |
| NVIDIA AIF Pipeline Samples | CAD→USD, validación, optimización, metadata y connection points | https://nvidia-omniverse.github.io/aif-pipeline-samples/get-started/cad-to-usd-workflow.html |
| pvlib-python | Modelo físico PV de referencia / benchmark | https://pvlib-python.readthedocs.io/en/stable/ |
| IDTA AAS templates | Semántica interoperable, technical data, nameplate, BOM/simulation | https://industrialdigitaltwin.org/en/content-hub/submodels |

Las versiones FreeCAD/KiCad son las publicadas como estables en las páginas oficiales consultadas el 29-11-2026. Instalarlas como aplicaciones, no dentro del entorno Python del repositorio. No tocar el Torch/CUDA .venv. Para AIF CLI seguir el entorno aislado que exige su documentación (Python 3.10–3.12/uv).

## 6. CAD y archivos que deben recibirse

| Activo | Archivo ideal del fabricante | Alternativa si no se entrega |
|---|---|---|
| CSUN165-36M | STEP/IGES, plano de marco, caja y taladros | Reconstrucción por medición del módulo real y dibujo de revisión |
| XTRA2210N-XDS2 | STEP/IGES, montaje, terminal covers y dibujo | FreeCAD paramétrico desde planos OEM + medidas físicas |
| LP12100GB001 | STEP, terminal M8, planos y conectores de comunicación | Modelo paramétrico medido, con conectores separados |
| IP500-12-Plus | STEP, mounting hole, terminal block, fan, port layout | Reconstrucción por plano y medición de unidad |
| Eastron DCM230-2/alternative | STEP, dimensión DIN, wiring, order code exacto | Geometría paramétrica una vez resuelta la variante |
| SDM120-M MID | STEP y drawing MID exacto | Geometría paramétrica de carcasa, bornes, frontal y clip DIN |
| ESP32-S3-WROOM-1-N16R8 | STEP oficial de módulo, DXF/footprint | Ya existe STEP oficial descargable |
| NG-DAQ-S3-R1 | STEP generado desde la PCB KiCad liberada | No aplica: es diseño propio |
| Load bank | CAD de resistencia/ventilador/protección si se compra; hoja térmica | CAD desde MPN exactos y diseño térmico aprobado |
| Cabinet/mechanical assembly | CAD del armario/riel/terminales | Reconstrucción desde catálogos y layout aprobado |

Guardar cada archivo con nombre normalizado, revisión, URL de procedencia, permiso de redistribución, checksum SHA-256 y estado. Descargar gratis no equivale a licencia open-source.

## 7. Proveedores y canales de adquisición en Lima

Estos son canales para cotizar; ninguno tiene inventario confirmado de todos los SKU del banco. Para XTRA2210N-XDS2 se encontró además una referencia web de Planck Solar a S/ 488,75 (ver sección 7.1); no es stock ni cotización formal. La página de LiTech muestra el modelo LP12100GB001 como «Disponible para reserva» y presenta $0.00 en la ficha web; eso no es precio comercial ni prueba de disponibilidad. Solicitar oferta formal, plazo y stock físico. Pedir cotización con código completo, datasheet, marca, garantía, stock y comprobante.

| Proveedor | Uso para el proyecto | Contacto / ubicación | Confirmación pendiente |
|---|---|---|---|
| [EPEVER Perú / REGE IMPORT SAC](https://www.epeversolarperu.com/) | MPPT e inversor EPEVER; se presenta como distribuidor autorizado | Calle 20 Mz X Lt 16 Urb. Coopip, SMP; ventas Av. Argentina 344 Int. L26–28; +51 998 343 708 / 977 361 711 / 991 771 057 | SKU, stock, precio, garantía, protocolo, CAD y autorización vigente |
| [Villacontrol SAC](https://villacontrolperu.com/) | Diseño/fabricación/ensamble PCB SMD/THT e ingeniería inversa; también impresión 3D | Ca. Las Ortigas Mz D6 Lt 9, Santa Anita; +51 982 051 853; ventas@villacontrolperu.com | Cotizar después del release de esquemático/PCB, BOM MPN, Gerber/ODB++, CPL y DFM |
| [DELCOMP](https://delcomp.pe/) | Segunda cotización de fabricación/ensamble/programación PCB | Jirón Belisario Flores 134, Lince; +51 1 497 5622 | Verificar servicios, capacidad, plazos, lotes y test incluido |
| [Energit Group](https://energit.pe/nosotros/) | Fabricación de gabinetes y cajas metálicas; proveedor potencial de envolvente | Av. Nicolás de Piérola 1727, Tienda 109, Cercado; +51 998 228 687; ventas@energitperu.com | Su página indica IP20; no aceptar hasta definir IP, ventilación, accesos y plano del gabinete. Pedir material/espesor/acabado y cotización |
| [MANELSA](https://manelsa.com.pe/contacto/) | Proveedor/ingeniería de tableros eléctricos y componentes, candidato para revisión o cotización de panel | Av. Óscar R. Benavides 1215, Lima; +51 1 619 6200 | Confirmar atención de gabinete pequeño de laboratorio, alcance, certificación y presupuesto |
| SOELHO Electricidad Industrial | Material eléctrico industrial, canalización, protección y puesta a tierra | Av. Franklin D. Roosevelt 379, Lima; +51 977 573 708 | Pedir datasheets y MPN de cada protección/bornera; verificar stock |
| [IMPOSSOL Perú](https://imposolperu.com/nosotros/) | Segundo canal para equipos y accesorios solares; no se da por hecho que tenga el EPEVER exacto | Jr. Paruro 1353 Int.179, Cercado; +51 924 740 273 | Consultar compatibilidad/stock y ficha antes de cotizar |
| [Electrónica Industrial del Sur (ELECSUR)](https://elecsur.com/) | Componentes y accesorios electrónicos de Paruro; compras menores de prototipo | Jr. Paruro 1349, Cercado; +51 994 085 029 | Verificar MPN exacto, hoja técnica y procedencia; no usar como única fuente de piezas de seguridad |

Fuentes:
- EPEVER Perú informa que REGE IMPORT SAC comercializa la marca y publica direcciones/teléfonos y delivery: https://www.epeversolarperu.com/
- Villacontrol describe diseño PCB, fabricación, montaje y pruebas: https://villacontrolperu.com/servicios/
- Energit Group fabrica cajas y gabinetes de acero LAF y publica protección IP20, teléfono, dirección y correo. IP20 no se acepta automáticamente para la envolvente final del banco: https://energit.pe/nosotros/
- DELCOMP declara diseño hardware, fabricación PCB, ensamblaje SMD/THT, telemetría/control y firmware: https://delcomp.pe/
- MANELSA publica sus datos de ventas y dirección de Lima: https://manelsa.com.pe/contacto/
- IMPOSSOL declara importación/comercialización de equipos fotovoltaicos y publica datos de contacto: https://imposolperu.com/nosotros/
- ELECSUR publica datos de contacto y dirección en Paruro: https://elecsur.com/
- Los datos de comercios son canales de contacto, no validación de stock, precio o calidad del componente exacto.

No usar proveedores minoristas de componentes como fuente de dispositivos metrológicos/seguridad sin comprobar modelo, MPN, ratings y trazabilidad. Para DCM230/SDM120 y equipos EPEVER, el OEM o distribuidor autorizado debe proveer documentación y garantía.

## 7.1 Referencia de precio local observada — MPPT (no es cotización)

Planck Solar Perú publica el **EPEVER XTRA2210N-XDS2 20 A, 12/24 V** a **S/ 488,75** en su tienda y muestra opciones de añadir al carrito/comprar por WhatsApp. Página de categoría consultada el 29-11-2026:

https://plancksolar.pe/tienda/page/6/?filter_category=monofaciales%2Creguladores-de-carga%2Cinversores-hibridos

Este importe es una referencia pública de listado, no una cotización formal, factura proforma ni confirmación de stock. Antes de comprar, pedir por escrito: SKU completo, stock físico, precio final con IGV, garantía, fecha de despacho, manual/firmware, Modbus map y STEP/IGES. No se identificó en esa búsqueda un listado exacto del EPEVER IP500-12-Plus, LiTech LP12100GB001 o los dos medidores Eastron con código aprobado. La página LiTech del modelo seleccionado muestra “Disponible para reserva” y $0.00, que no equivale a precio comercial ni inventario confirmado.

## 8. Responsables y delegación concreta

| Responsable | Entregable que debe devolver |
|---|---|
| Propietario del proyecto | Fotos de placas/series de todos los equipos, confirmar cuáles ya posee, medidas físicas y acceso al laboratorio |
| Eastron | Resolución escrita de la ambigüedad DCM230-2; full code, rango mínimo, aux supply, shunt, wiring, Modbus map, STEP |
| EPEVER / REGE IMPORT | STEP/drawing XTRA, protocolo Modbus XTRA, protocol/register table IP500-12-Plus, exact model suffix and pinout/isolation |
| LiTech | Datasheet/STEP LP12100GB001, revisión BMS, pinout, CAN/Modbus register map, charging limits |
| CSUN / Red Solar | Confirmación de placa/revisión, datasheet original y CAD |
| Ingeniero eléctrico | Unifilar, Measurement Point Schedule, ratings de protecciones/shunts/cables, grounding, SLD and enclosure review |
| Fabricante PCB | DFM, cotización y fabricación tras recibir release package |
| Integrador CAD | Construcción paramétrica de assets sin STEP y ensamblaje de accesorios, montaje y cableado a partir de planos aprobados |

## 9. Criterio de finalización

No marcar un activo como terminado por aparecer en el stage. Debe tener: geometría verificable; origen/licencia; montaje y conexiones; semántica; ports; modelo de comportamiento; señales con escalas/unidades; sincronización temporal y calidad; y evidencia de validación. El gemelo completo requiere geometría + topología + física + telemetría + validación, no sólo apariencia 3D.
