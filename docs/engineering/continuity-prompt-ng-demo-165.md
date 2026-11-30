# PROMPT DE CONTINUIDAD Y CONTINGENCIA — NOMOYRA GRID TWIN / NG-DEMO-165

**Revisión:** 2026-11-29  
**Uso:** pegar este documento completo al iniciar una nueva conversación o recuperar contexto.  
**Regla obligatoria:** leer primero el estado actual de GitHub y este prompt. Actualizar este archivo al terminar cada bloque de ingeniería, adquisición o cambio de decisión; commitear el prompt junto con el cambio correspondiente en la rama feature. Nunca dejar que una conversación dependa sólo de la memoria del asistente.

## 1. Misión

Completar Nomoyra Grid Twin y el gemelo NG-DEMO-165 con geometría rastreable, ensamblaje real, datos semánticos, topología física, modelos, telemetría, validación y visualización Omniverse. No aceptar cubos genéricos como resultado final. No reinventar componentes o pipelines existentes si hay herramientas estándar reutilizables. Cuando falte un CAD OEM, conseguirlo al fabricante o reconstruirlo paramétricamente desde planos y medidas verificables, dejando clara su procedencia.

Trabajar con rigor: diferenciar dato confirmado, ficha de tercero, hipótesis, decisión pendiente, CAD OEM, CAD reconstruido, placeholder, candidato de compra, hardware poseído, instalado y comisionado. No fabricar SKU, precios, inventario, mapas Modbus, registros, dimensiones, ratings, certificaciones, conexiones, protecciones o resultados de prueba.

## 2. Repositorio, rama y protección de Git

Repositorio: https://github.com/ValentinoAlvarado/NomoyraGridTwin  
Rama de trabajo: feature/architecture-baseline-v0.2  
PR #1 hacia main: abierto, draft. No fusionar, cerrar ni cambiarlo a Ready sin permiso expreso.  
main debe permanecer intacta. Todo el trabajo nuevo debe ir a feature/architecture-baseline-v0.2.

Últimos valores verificados antes de la sincronización local del propietario:
- feature HEAD remoto verificado antes de esta actualización del prompt: 3fa2281a9a8f285fb4b95d172e1ad91fc155f8cb.
- main HEAD: 74bdd131df7e0335cb1689df1aea273f7c6e3a5d (reconsultar antes de usar).
- PR #1: open, draft, merged=false (reconsultar antes de usar).
El commit de este prompt será posterior a ese HEAD. Estos valores son una referencia de continuidad, no sustituyen la verificación en vivo de branch, main y PR.

El propietario ejecutó git fetch y git pull --ff-only origin feature/architecture-baseline-v0.2 en C:\Projects\NomoyraGridTwin. El fast-forward terminó correctamente en bdbe7d6. Después del pull quedaban seis grupos locales no rastreados:
- apps/omniverse-streaming/public/
- apps/platform-web/package-lock.json
- database/sql/
- diagrams/architecture/NG_Data_And_Command_Planes.svg
- diagrams/architecture/NG_System_Context.svg
- diagrams/uml/

No se han inspeccionado aún sus contenidos. No borrarlos, no sobrescribirlos, no usar git clean, git reset --hard, git checkout --, git restore indiscriminado ni git add . / git add -A. No asumir que son descartables. Primero inventariar tamaño, tipo y hashes; generar copia de seguridad fuera del repositorio; inspeccionar; incorporar selectivamente en commit separado si corresponde. No ejecutar comandos destructivos para limpiar el working tree.

Comandos no destructivos para empezar en PowerShell:
    git status --short
    git branch --show-current
    git rev-parse HEAD
    git fetch origin
    git status -sb
    git ls-files --others --exclude-standard
    Get-ChildItem -Force -Recurse apps/omniverse-streaming/public,apps/platform-web/package-lock.json,database/sql,diagrams/architecture/NG_Data_And_Command_Planes.svg,diagrams/architecture/NG_System_Context.svg,diagrams/uml -ErrorAction SilentlyContinue | Select-Object FullName,Length,LastWriteTime

Antes de cada pull, comprobar que el árbol no contenga cambios propios que puedan colisionar. No usar stash -u sin respaldo explícito de los untracked.

## 3. Entorno local — no romperlo

- Windows, PyCharm, repo local C:\Projects\NomoyraGridTwin.
- Python 3.13.2 dentro de un único .venv del proyecto.
- PyTorch 2.9.0+cu128 / torchvision 0.24.0+cu128 / CUDA activa / NVIDIA RTX 4060 Laptop GPU.
- PostgreSQL 17, base nomoyra_grid_twin_dev; roles nomoyra_owner NOLOGIN, nomoyra_migrator y nomoyra_app; migración 0003_tenant_integrity_rls y RLS/tenant isolation.
- No crear otro .venv del proyecto. No instalar o actualizar paquetes que cambien torch, torchvision o CUDA. Para cualquier dependencia Python del proyecto: python -m pip install --dry-run primero.
- FreeCAD, KiCad, USD Composer y utilidades CAD se instalan como aplicaciones de escritorio separadas; no dentro del .venv. NVIDIA AIF Pipeline Samples documenta un entorno de CLI que usa Python 3.10–3.12/uv sync; mantenerlo aislado del .venv con Torch.
- No versionar tokens, claves, passwords, certificados privados ni .env reales.

## 4. Sistema NG-DEMO-165 — configuración candidata

Banco solar aislado, nominal 12,8 V. No es sistema conectado a red ni PCS certificado. El propietario declara poseer un panel CSUN165-36M de 165 W; verificar su placa real.

### Panel PV
- CSUN165-36M, 165 W, cantidad candidata 1.
- Una ficha de tercero de Red Solar identifica el CSUN165-36M fabricado por CSUN para Red Solar y publica Pmax 165 W, Vmp 18,95 V, Imp 8,71 A, Voc 22,35 V, Isc 9,15 A, tolerancia ±3 %, 1480×670×35 mm, 12,5 kg y fusible 15 A.
- Fuente secundaria: https://autosolar.es/pdf/Red-solar-165W-ficha.pdf
- No es ficha OEM directa ni prueba del hardware particular del propietario. Fotografiar placa frontal/trasera, número de serie, junction box y conectores; confirmar revisión, Voc/Isc, Vmp/Imp y dimensiones. No usar ficha de panel diferente aunque comparta 165 W.

### Controlador MPPT
- EPEVER XTRA2210N-XDS2, candidato 1.
- Familia XTRA2210N de 20 A; 12/24 V; manual XTRA N menciona potencia nominal PV para sistema 12 V de 260 W y comunicación RS485. Dimensiones de familia 217×158×56,5 mm deben contrastarse con el sufijo XDS2 y revisión exactos.
- Manual OEM de referencia: https://www.epever.com/upload/file/2108/XTRA-N-Manual-EN-V4.0%28ETL%29.pdf
- Solicitar STEP/IGES, plano, versión de firmware, perfil LiFePO4 soportado y mapa Modbus del modelo exacto. Ajustar el perfil de carga únicamente a partir del manual de batería y límites BMS.

### Batería LiFePO4
- LiTech LP12100GB001, candidata 1.
- Página OEM: https://litechpower.com/es/producto/lifepo4-12v-12-8v-100ah-battery-pack-lp12100gb001/
- El fabricante publica 12,8 V, 100 Ah/1280 Wh, rango 10–14,6 V, descarga continua máxima 100 A, pico 320 A, dimensiones 282×225×225 mm, 13 kg, terminales M8 y opciones de comunicación CANBus, Modbus RS485/232, UART y Bluetooth.
- Obtener datasheet exacta y revisión, modelo BMS, pinout, límites de carga, corriente y temperatura, mapa CAN/Modbus coincidente con la variante, STEP y plano de terminales. La declaración de protocolo no equivale a mapa de registros utilizable.

### Inversor
- EPEVER IP500-12-Plus, candidato 1.
- Manual OEM: https://www.epever.com/upload/file/2108/IPower-Plus-Manual-EN-V2.1.pdf
- Modelo 12 V DC, salida 220/230 V AC, 500 W continuos, surge nominal publicada 1000 W por 5 s para el IP500.
- Envolvente del manual: 286×163,5×78 mm para IP500-xx-Plus; verificar variante y dibujo exactos.
- RJ45 RS485 pinout que aparece en el manual: pines 1/2 = 5 V DC; pines 3/4 = RS485-B; pines 5/6 = RS485-A; pines 7/8 = GND. No usar pines 1/2 para alimentar el DAQ ni conectar a ciegas.
- El manual confirma puerto RS485 y pinout, pero no entrega un mapa Modbus de registros en ese documento. Solicitar al OEM protocolo/software oficial y register map para IP500-12-Plus, confirmar aislamiento galvánico del puerto y uso de los pines 5 V. No programar a partir de un mapa de terceros sin verificarlo con pruebas.
- El enlace del puerto RS485 no autoriza control físico.

### Medición DC — Eastron DCM230: HOLD por conflicto de variante y cableado
- Dos puntos previstos: lado PV/MPPT y rama batería. No comprar ni cablear todavía.
- Ficha OEM DCM230 Series 2024: https://www.eastrongroup.com/eastrongroup/2024/08/10/eastrondcm230dinrailmounteddcpowerandenergymetersdatasheet.pdf
  - Tabla de order options: DCM230-1 = auxiliar 85–276 VAC; DCM230-2 = auxiliar 9–40 V DC.
  - La familia declara medidas de tensión desde 5 V DC (opciones 5–1000/600/300 V), shunt 75/60/45 mV, RS485 Modbus RTU.
  - Dimensiones de familia: 100 mm alto × 36 mm ancho × 63 mm profundidad; DIN 35mm; IP51 interior.
  - **Conflicto de cableado:** los dibujos de la página 2 parecen invertir etiquetas frente a la tabla: el dibujo que pone DCM230-1 muestra AUX+/AUX− DC y el dibujo DCM230-2 muestra L/N AC. No cablear con ese dibujo sin corrección escrita del OEM.
- Manual DCM230-2 V2.0 2025: https://www.eastron-meters.com/eastron-meters/2025/09/03/dcm230user%C2%A0manual%C2%A0v2.0.pdf
  - Lista modelos específicos DCM230-2-150 (150A/75mV; tensión 100–1000V DC) y DCM230-2-200/300/400/600/800, cuya tabla no indica rango de tensión. Especificación general indica mínimo 100V DC, auxiliar 9–40V DC.
  - No asumir que el manual de variantes current-rated se aplica al DCM230-2 estándar de la tabla de opciones de 2024.
- Conclusión: no rechazar toda la familia ni asumir que todo DCM230-2 es compatible. El DCM230-2 estándar de la tabla 2024 podría medir una rama de 12,8V desde 5V y usar auxiliar 9–40V; los modelos específicos DCM230-2-150 y otras variantes del manual 2025 no deben asumirse aptos para tensión baja. Estado de ambos puntos: HOLD_OEM_VARIANT_RECONCILIATION_REQUIRED.
- Enviar los dos documentos a Eastron y solicitar respuesta escrita con full order code/revisión, tensión mínima medida, auxiliar, terminales y plano corregido, shunt (mV y corriente primaria), overload, polaridad, register map y STEP/IGES. Contacto OEM: sales@eastrongroup.com; +86 0573 83698881.
- No cablear ni programar drivers a partir de un modelo genérico. Usar protocolo del SKU exacto.

### Medidor AC
- Eastron SDM120-M MID, candidato 1, 1P2W, 230 V nominal, 100–277 V AC, carga directa hasta 45 A, RS485 Modbus RTU, bidireccional, 18 mm de ancho.
- Página OEM: https://www.eastrongroup.com/product/ev-charging-metering/mid-din-rail-single-phase-multifunction-ev-charger-meter.html
- Confirmar order code MID, certificado, variante, dimensiones, bornes y register map.

### DAQ embebido propio
- Nombre interno propuesto: NG-DAQ-S3-R1; no existe PCB congelada.
- Módulo candidato ESP32-S3-WROOM-1-N16R8. Espressif ofrece STEP del módulo, no de la PCB personalizada: https://www.espressif.com/en/products/modules/esp32/esp32-s3-wroom-1
- Transceptor aislado candidato TI ISOW1412: https://www.ti.com/product/ISOW1412. Interfaz RS485/422 aislada hasta 500 kbps, aislamiento reforzado y DC-DC integrado según TI. Selección final depende de segmentos, alimentación, EMC, aislamiento y revisión.
- Diseño previsto a evaluar: USB-C CDC, interfaces RS485 aisladas, fuente protegida, TVS/ESD, protección de polaridad y DS18B20. El número de puertos/segmentos no está congelado: determinarlo a partir de los buses, direcciones, velocidades, protocolos y límites de aislamiento reales.
- NMY-PA-001 está retirado. No reutilizar su PCB, MCU, firmware, topología, barreras de aislamiento ni BOM.
- No congelar GPIO, pinmap, esquemático, PCB outline, creepage/clearance ni BOM sin ERC, revisión de esquema, placement/routing, DRC, DFM y aprobación electrónica.

### Banco de cargas y estructura física
- La carga resistiva AC aún no tiene escalones, rating térmico, ventilación, guardas ni protección aprobados.
- Deben modelarse también: riel DIN de 35 mm, backplate, bastidor/soportes, envolvente, terminales, ductos, prensaestopas, barras, shunts, cubiertas, protecciones, cableado, fijación, radio de curvatura, ventilación y puesta a tierra.
- No asignar corrientes nominales, calibres, secciones, fusibles, interruptores, conectores o grado IP por intuición. Derivarlos de unifilar, manuales, cálculos y revisión de personal competente.

### PLC
- Siemens S7-1200 G2 se difiere. Primero desarrollar/simular con TIA Portal/PLCSIM si la licencia y la CPU virtual exacta están disponibles. No comprar PLC sin requisito de control claro.

## 5. Arquitectura software y digital thread existente

Flujo previsto: ESP32/medidores → RS485/CAN → NG-DAQ → USB CDC/JSONL → Edge Runtime Python → SQLite outbox → MQTT 5/QoS1 → Platform API FastAPI con JWT → PostgreSQL 17/RLS → Twin Core → React y NVIDIA Omniverse Kit/OpenUSD.

- Platform API: FastAPI, JWT RS256, RBAC, registros Site/Asset/Device/Signal y Measurement Events normalizados.
- PostgreSQL: RLS/tenant isolation, SQLAlchemy/Alembic.
- Edge: simulador, SQLite outbox, MQTT 5/QoS1, consumer protegido API y serial DS18B20 ya presente en rama.
- Weather Ingestion: Open-Meteo snapshots; Forecast/NWP y Satellite Radiation deben separarse como FORECAST y ESTIMATED. DS18B20/medidores son MEASURED. No mandar meteorología como MeasurementEvent ni confundir irradiancia W/m² con potencia eléctrica W.
- Twin Core: System Energy Balance v0.1; no afirmar que existen ocho gemelos completos.
- React/TypeScript y Omniverse streaming/WebRTC existen; no son equivalentes a la consola principal ni a telemetría física.
- No hay drivers físicos completos, register maps OEM completos, hardware commissioning ni control físico validado.
- assets/scenes/nomoyra_grid_twin_v001.usda es la escena base. No sobrescribirla.
- assets/digital-twin/ng-demo-165/ng_demo_165_blockout_v001.usda es un stage independiente, L0 conceptual, metrosPerUnit=0.01, Y-up. No es CAD de fabricante ni geometría de fabricación.
- Postgres/API es fuente de verdad de identidad/datos; USD es representación. Mantener assetKey/primPath estable; assetId real sólo después de registrar UUID real en API.
- Separar L0 geometría, L1 telemetría, L2 modelo físico validado, L3 predictor validado y L4 control supervisado con HIL/FAT/SAT.
- Omniverse/React no deben escribir directamente en actuadores. Command plane separado y supervisado.

## 6. Herramientas y librerías para reutilizar

- FreeCAD 1.1.4 (estable, verificado 2026-11-29): https://www.freecad.org/downloads.php — parametric CAD, STEP. LGPL-2.0-or-later para el software; cada asset de biblioteca tiene licencia separada.
- KiCad 10.0.8 Windows (release 2026-10-30): https://www.kicad.org/download/windows/ — esquemáticos, PCB, footprints, STEP de montaje, ERC/DRC.
- NVIDIA CAD-to-USD AIF Pipeline Samples: https://nvidia-omniverse.github.io/aif-pipeline-samples/get-started/cad-to-usd-workflow.html — conversión, validación, optimización, metadatos y connection points; GUI y CLI. Comprobar compatibilidad del Composer/Kit y mantener entorno CLI independiente.
- Espressif ESP32-S3-WROOM-1: STEP oficial del módulo y datasheet.
- TI ISOW1412: hoja técnica y certificados OEM.
- IDTA AAS submodels: https://industrialdigitaltwin.org/en/content-hub/submodels — evaluar 02003 Technical Data, 02005 Simulation Models, 02006 Digital Nameplate, 02008 Time Series Data, 02011 Hierarchical Structures/BOM.
- pvlib-python: https://pvlib-python.readthedocs.io/en/stable/ — benchmark físico PV; no sustituir el modelo actual sin comparación.
- OpenEMS: https://docs.openems.io/ — patrones EMS/driver, referencia y gap analysis, no reemplazo automático.
- LibreSolar: https://github.com/LibreSolar — referencia abierta de hardware/firmware MPPT/BMS; no asumir drop-in replacement certificado.
- TraceParts y bibliotecas CAD: la descarga gratuita no implica licencia libre o derecho a redistribuir. Guardar licencia por archivo/asset. Usar STEP OEM primero y reconstrucción controlada como alternativa.

## 7. Proveedores locales identificados (canales de cotización, no stock confirmado)

- EPEVER Perú / REGE IMPORT SAC: https://www.epeversolarperu.com/ — el sitio se presenta como distribuidor autorizado, pero verificar autorización actual; Calle 20 Mz X Lt 16 Urb. Coopip, SMP; ventas Av. Argentina 344 Int. L26–28; +51 998 343 708 / 977 361 711 / 991 771 057.
- Planck Solar Perú: https://plancksolar.pe/tienda/page/6/?filter_category=monofaciales%2Creguladores-de-carga%2Cinversores-hibridos — listaba EPEVER XTRA2210N-XDS2 20A a S/ 488,75 el 29-11-2026, add-to-cart / WhatsApp. Es precio público listado, no cotización ni stock confirmado; pedir precio final con IGV, garantía y despacho.
- Villacontrol SAC: https://villacontrolperu.com/ — fabricación PCB https://villacontrolperu.com/fabricacion-de-pcb/; ensamble SMD/THT https://villacontrolperu.com/ensamblaje-de-pcb/; ingeniería inversa e impresión 3D; Ca. Las Ortigas Mz D6 Lt 9, Santa Anita; +51 982 051 853; ventas@villacontrolperu.com. Cotizar sólo después de liberar diseño.
- DELCOMP: https://delcomp.pe/ — diseño hardware, fabricación PCB, ensamble SMD/THT, telemetría/control y software/firmware; Jr. Belisario Flores 134, Lince; +51 1 497 5622.
- Energit Group EIRL: https://energit.pe/nosotros/ — fabrica cajas metálicas de acero LAF, pero publica IP20. Av. Nicolás de Piérola 1727 Tienda 109, Cercado; +51 998 228 687; ventas@energitperu.com. Usar sólo si diseña una envolvente que cumpla el IP/temperatura/acceso finalmente especificados.
- MANELSA: https://manelsa.com.pe/contacto/ — tableros/soluciones eléctricas; Av. Óscar R. Benavides 1215, Lima; +51 1 619 6200; ventas@manelsa.com.pe. Consultar si acepta un banco pequeño.
- IMPOSSOL Perú: https://imposolperu.com/nosotros/ — importación/comercialización fotovoltaica; Jr. Paruro 1353 Int.179, Cercado; +51 924 740 273 / 972 026 284; ventas@imposolperu.com.
- ELECSUR: https://elecsur.com/ — componentes electrónicos, Jr. Paruro 1349 Tienda 4, Cercado; +51 1 428 9337 / 994 085 029. Sólo piezas de prototipo no críticas después de validar MPN y trazabilidad.
- SOELHO Electricidad Industrial: Av. Franklin D. Roosevelt 379; +51 977 573 708. Sólo ficha de comercio local en esta revisión; URL oficial no verificada.

Stock/precio: ninguno de los canales anteriores confirma stock de todos los SKU. La página LiTech LP12100GB001 muestra "Disponible para reserva" y $0.00; esto no es precio ni inventario firme. Solicitar cotización formal, fecha de despacho y garantía.

## 8. Documentos y entregables de adquisición en repositorio

- assets/digital-twin/ng-demo-165/asset_manifest.json
- assets/digital-twin/ng-demo-165/asset_acquisition_matrix.json
- assets/digital-twin/ng-demo-165/ng_demo_165_blockout_v001.usda
- assets/digital-twin/ng-demo-165/README.md
- docs/engineering/digital-twin-3d-asset-pipeline.md
- docs/engineering/ng-demo-165-open-cad-and-twin-closure.md
- docs/engineering/ng-demo-165-acquisition-dossier.md
- docs/engineering/ng-demo-165-rfq-templates.md
- docs/engineering/ng-demo-165-field-measurement-and-rfq-checklist.md
- docs/engineering/local-working-tree-preservation.md
- scripts/LOCAL_UNTRACKED_BACKUP.ps1

No reemplazar estos documentos a ciegas: fetch y sha antes de update_file.

## 9. Orden obligatorio de ejecución

1. Leer este prompt y verificar estado real de GitHub/PR/rama/local working tree.
2. Preservar y revisar untracked; no limpiar ni add indiscriminado.
3. Recoger fotografías de nameplates/seriales del panel, MPPT, batería, inversor y medidores disponibles.
4. Enviar RFQ al fabricante/distribuidor con solicitudes concretas de SKU, CAD, manuales, map/register, revisiones y stock; guardar respuestas.
5. Reconciliar Eastron DCM230-2 con documentos OEM 2024/2025 y la contradicción de la página 2 del wiring diagram antes de seleccionar/cablear el medidor.
6. Cerrar unifilar y Measurement Point Schedule; luego dimensionar shunt, fusibles, cable, desconectadores, conectores y envolvente.
7. Solicitar STEP/IGES; si no lo dan, construir paramétricamente en FreeCAD desde planos o medir cada unidad. Mantener FCStd source + STEP exchange + referencias + tolerancias.
8. Completar NG-DAQ en KiCad: requisitos, arquitectura de bus, esquemático, revisión, ERC, footprints exactos, placement/routing, DRC, DFM, Gerber, BOM MPN, CPL y export STEP. No fabricar hasta aprobar.
9. Convertir STEP→USD con NVIDIA AIF Pipeline; comprobar unidad, eje, jerarquía, metadata, ports y connection points en Kit.
10. Ensamblar sistema completo: panel + soportes + MPPT + batería + inversor + medición + DAQ + protecciones + cargas + conductos + gabinete.
11. Implementar drivers con register maps OEM versionados; probar polling y aislamiento primero en banco seguro.
12. Ingerir un primer canal real Edge→API→Postgres→Twin Core→Kit/React; mostrar unidad, timestamp, quality, provenance.
13. Construir y validar modelos físicos y el banco de cargas; contrastar con instrumentos de referencia calibrados.
14. Sólo después etiquetar cada activo con etapa L0/L1/L2/L3/L4 y evidencia. No declarar commissioning si no se completaron pruebas físicas.

## 10. Regla de continuidad por paso

Al completar cada bloque de trabajo:
- actualizar este archivo con decisiones, comandos, pruebas, SHAs y tareas pendientes;
- actualizar matrix/manifest afectados;
- commit en feature branch, nunca main;
- verificar HEAD y PR;
- entregar el enlace al archivo y una copia descargable en el chat si el bloque lo requiere.
No prometer trabajo futuro o en segundo plano. Cada respuesta ejecuta lo que sea posible en esa sesión y declara qué queda delegado al propietario, proveedor, técnico o ingeniero.

## 11. Delegaciones que deben quedar listas

- Propietario del hardware: fotos de placas/seriales, confirmar qué equipo ya posee y facilitar medidas físicas.
- Eastron: esclarecer rango real mínimo del DCM230-2 por orden code, auxiliares, shunt, wiring, Modbus map y CAD.
- EPEVER / distribuidor: STEP, drawings, XTRA Modbus map y IP500-12-Plus protocol/register table; confirmar aislamiento de puerto.
- LiTech: STEP, datasheet, BMS type, wiring/pinout, register map/DBC and charge limits.
- CSUN/Red Solar: datasheet de revisión exacta, CAD y trazabilidad del panel.
- Ingeniero eléctrico: revisión del unifilar, protecciones, shunts, conductores, aislamiento, puesta a tierra, gabinete y banco de cargas.
- Fabricante PCB: DFM, cotización, fabricación y montaje después de aprobar archivos release.


## 12. Actualización de contingencia — adquisición y archivos locales

Último estado documentado en esta revisión:
- Se añadió una matriz de adquisición con 11 activos y schedule de compra de 20 líneas; la matriz incluye 7 canales/proveedores locales.
- Se añadió expediente de adquisición, plantillas RFQ, hoja de levantamiento físico y checklist CAD/medición.
- Script seguro de copia de seguridad: scripts/LOCAL_UNTRACKED_BACKUP.ps1. El propietario lo ejecutó correctamente el 2026-11-29: carpeta C:\\Projects\\NomoyraGridTwin_local_untracked_backup_20261129_150246; manifiesto backup_manifest.csv; 8 archivos copiados; 0 fallos SHA-256; originales intactos; no se realizó operación Git destructiva.
- El contenido del backup aún no se ha inventariado por archivo. El último git status --short mostró siete grupos untracked: apps/omniverse-streaming/public/, apps/platform-web/package-lock.json, database/sql/, diagrams/architecture/NG_Data_And_Command_Planes.svg, diagrams/architecture/NG_System_Context.svg, diagrams/uml/ y scripts/. No borrar ni incorporar indiscriminadamente.
- El panel CSUN165-36M es el único equipo declarado como poseído; no se ha visto su placa física.
- El LP12100GB001 figura en la web del fabricante como “Disponible para reserva” y precio $0.00; no es cotización ni stock confirmado.
- Herramientas instalables actuales: FreeCAD 1.1.4 y KiCad 10.0.8; aplicaciones independientes, fuera del .venv Python/Torch/CUDA. Usar NVIDIA AIF Pipeline Samples para CAD→USD, en entorno aislado del .venv.
- La escena NG-DEMO-165 sigue siendo blockout L0 conceptual, no fue abierta ni validada visualmente en USD Composer/Kit. No hay STEP OEM descargado todavía; la página de Espressif sí publica STEP para ESP32-S3-WROOM-1.
- Nunca afirmar que el gemelo se terminó por la escena. La geometría final requiere CAD del fabricante o reconstrucción paramétrica/medida con fuente, tolerancia y licencia documentadas.


## 13. Referencia comercial añadida — 29-11-2026

Se localizó un listado peruano para el EPEVER XTRA2210N-XDS2 20A a S/ 488,75 en Planck Solar Perú. No se ha confirmado stock ni precio final con IGV; no es cotización formal. Link: https://plancksolar.pe/tienda/page/6/?filter_category=monofaciales%2Creguladores-de-carga%2Cinversores-hibridos

El matrix incluye retailer_price_references y no_exact_local_listing_found_on_review. Las demás piezas siguen en cotización/hold según la matriz. Ningún RFQ ha sido enviado desde ChatGPT.


## 14. Verificación adicional del USDA — 2026-11-29

Se detectó y corrigió una discrepancia residual: el prim del medidor DC de batería conservaba metadata heredada de rechazo. En el commit anterior a esta sección, ambos prims DC se alinearon:
- selectionStatus = HOLD_OEM_VARIANT_RECONCILIATION_REQUIRED
- activeInSystem = false
- includedInCandidateConfiguration = true
- candidateVariant = DCM230-2 standard DC auxiliary variant from 2024 datasheet, full order code pending

Resultado de validación textual del USDA:
- 2 marcadores HOLD.
- 0 marcadores REJECTED_FOR_12V_DC_VOLTAGE_MEASUREMENT.
- Ambos prims mantienen assetKeys y prim paths originales.
- No hay validación gráfica en USD Composer/Kit ni pruebas de hardware.

HEAD de feature inmediatamente antes de esta actualización: 273a3aaffd19ef9838d33c64d0df1aab7b797423. El nuevo commit del prompt será el HEAD siguiente. Consultar siempre el valor remoto real.


## 15. Diagnóstico de estación Omniverse — 2026-11-29 15:09 (hora local)

Diagnóstico ejecutado por el propietario en C:\Projects\NomoyraGridTwin:
- GPU: NVIDIA GeForce RTX 4060 Laptop, 8,188 MiB VRAM visible por nvidia-smi; driver 616.56; CUDA UMD 13.4; GPU idle durante la consulta.
- RAM física informada por PowerShell: 15.7 GB (redondeada a un decimal).
- Disco C:: tamaño 951.6 GB, espacio libre reportado 0 GB al redondear a un decimal; se debe confirmar en bytes y revisar si existen otros volúmenes con espacio. No instalar Kit/Composer mientras C: esté sin espacio.
- No se encontró kit.exe en PATH ni directorios Omniverse en %LOCALAPPDATA%\ov\pkg o %LOCALAPPDATA%\NVIDIA Corporation\Omniverse. En C:\Program Files\NVIDIA Corporation sólo se listaron FrameViewSDK, Installer2, NGCCLI, Nsight Compute/Systems, NvContainer, NVIDIA app, NVIDIA Broadcast, NvTelemetry y vGPU Licensing. No asumir que Omniverse Kit/USD Composer esté instalado.
- No se encontraron usdchecker ni usdview en PATH.
- Node v24.22.2; npm 11.19.1.
- Rama local: feature/architecture-baseline-v0.2.
- git status --short: ?? apps/omniverse-streaming/public/; ?? apps/platform-web/package-lock.json; ?? database/sql/; ?? diagrams/architecture/NG_Data_And_Command_Planes.svg; ?? diagrams/architecture/NG_System_Context.svg; ?? diagrams/uml/; ?? scripts/.
- Diagnóstico no modificó el working tree.

Evaluación:
- Puede iniciarse ya el desarrollo del modelo físico/energético en código y la preparación de escenas USD, sin esperar la compra de hardware.
- No puede abrirse/probarse la escena en Kit/Composer hasta instalar la aplicación adecuada.
- La documentación oficial de USD Composer publica mínimo: 16 GB RAM, SSD con 50 GB disponibles, GeForce RTX 2070 y 8 GB VRAM. Página actualizada 2026-11-24: https://docs.omniverse.nvidia.com/composer/latest/requirements.html
- La tabla general vigente de requisitos de Kit publica Windows 11, 16 GB RAM, GeForce RTX 3070 y 250 GB de almacenamiento: https://docs.omniverse.nvidia.com/composer/latest/common/technical-requirements.html
- Con 15.7 GB mostrados, la RAM está en el límite inferior. RTX 4060 Laptop tiene 8 GB VRAM y arquitectura Ada, pero no equivale automáticamente a la RTX 3070 de escritorio indicada por la tabla general. Tratar la estación como capaz de comenzar desarrollo ligero, no garantizar rendimiento o compatibilidad completa de Kit para escenas complejas.
- No instalar software con C: a 0 GB libres. Primer siguiente paso: consultar espacio exacto en bytes y todos los volúmenes fijos; si hay otra unidad con espacio suficiente, definir rutas de instalación/cache; si no, liberar espacio de forma selectiva sin borrar carpetas de proyectos, venvs, datos, cachés o bibliotecas sin inventario.


## 16. Corrección de capacidad de almacenamiento — 2026-11-29

El diagnóstico anterior calculó C_Free_GB usando `$disk.Free`, propiedad inexistente en Win32_LogicalDisk; ese resultado de 0 GB era un error del comando, no el espacio real del volumen. El propietario ejecutó consulta correcta usando `$_.FreeSpace` y obtuvo:
- C: Windows-SSD, tamaño 951.6 GB.
- Espacio libre exacto aproximado: 187.375 GB (191,872 MB).
- Por tanto, C: no está lleno y la instalación de un entorno inicial no está bloqueada por falta absoluta de espacio.

Requisitos oficiales vigentes consultados:
- USD Composer app: mínimo 50 GB SSD disponibles, 16 GB RAM, RTX 2070 y 8 GB VRAM: https://docs.omniverse.nvidia.com/composer/latest/requirements.html
- Requisitos generales de Kit: 16 GB RAM, GeForce RTX 3070 y 250 GB storage: https://docs.omniverse.nvidia.com/composer/latest/common/technical-requirements.html
- NVIDIA Omniverse Launcher fue deprecado el 1-10-2025; no indicarlo como método de instalación. Recursos de Kit migrados a GitHub y NGC: https://developer.nvidia.com/omniverse/legacy-tools
- Repositorio público oficial NVIDIA Kit SDK EA2: https://github.com/NVIDIA-Omniverse/omniverse-kit
  - Kit Base Editor permite editar USD y desarrollar extensiones; SDK incluye kernel, herramientas y extensiones.
  - Windows SDK ZIP link vigente en README (EA2 111.1.0): https://d4i3qtqj3r0z5.cloudfront.net/kit-sdk%40111.1.0%2Bea2.windows-x86_64.release.zip
  - Requisitos explícitos SDK EA2 Windows: Windows 10/11 x86_64, GPU NVIDIA con RTX rendering, driver 595.97 o posterior, carpeta corta escribible, espacio para ZIP, extracción, shader caches y escenas. Driver local 616.56 supera el requisito de driver.
  - EA2 se declara developer preview/early access, APIs y extensiones pueden cambiar; physics authoring UI no viene incluida y playback physics se activa aparte. No asumir que EA2 es production-stable.
  - Kit general 250 GB es referencia general; 187.375 GB está por debajo de esa cifra, pero sí supera el mínimo publicado para USD Composer legacy app. No prometer cumplimiento integral de todos los workloads.
- Hardware local: RTX 4060 Laptop 8 GB; RAM 15.7 GB reportados; driver 616.56. Capacidad de trabajo inicial moderado razonable; no garantía de rendimiento con escenas grandes. Empezar con stage ligero y limitar texturas/shader cache. No actualizar driver sin necesidad.

Siguiente decisión: el almacenamiento ya permite evaluar una instalación inicial controlada del Kit SDK EA2 en C:\OmniverseKit; no usar Launcher. Antes de descargar, opcionalmente medir tamaño real del paquete/espacio de extracción; conservar margen de disco y no escribir dentro del repo ni del .venv.


## 17. Hallazgo de instalaciones Omniverse existentes — 2026-11-29

El usuario compartió captura del Explorador en la raíz C:\ que muestra los directorios:
- C:\OmniKit (fecha de modificación visible: 04-11-2026 21:28).
- C:\Omniverse (fecha de modificación visible: 04-11-2026 21:46).

Esto corrige las conclusiones de los diagnósticos anteriores: sólo se habían comprobado %LOCALAPPDATA%\ov\pkg, %LOCALAPPDATA%\NVIDIA Corporation\Omniverse, C:\Program Files\NVIDIA Corporation y el PATH; no se inspeccionó C:\OmniKit ni C:\Omniverse. Por tanto, NO afirmar que Kit/Omniverse no estaba instalado. La mera presencia de carpetas tampoco demuestra que haya una instalación ejecutable o una versión actual: inspeccionar contenidos, manifests, ejecutables, BAT de lanzamiento y paquetes .kit antes de decidir.

No descargar ni extraer otro SDK ni crear C:\OmniverseKit hasta terminar la inspección no destructiva de C:\OmniKit y C:\Omniverse. El usuario debe ejecutar comandos de inventario dirigidos a estas dos carpetas. No renombrar, mover, borrar ni modificar archivos existentes. Objetivo: determinar si son Kit SDK, Omniverse Launcher legacy, Composer/Kit app, muestras de desarrollo o datos de trabajo, identificar versiones y reutilizar la instalación existente si es compatible.


## 18. Omniverse SDK encontrado en C:\OmniKit — 2026-11-29

El usuario ejecutó inventario recursivo no destructivo de C:\OmniKit y C:\Omniverse. El resultado confirma que C:\OmniKit contiene una instalación completa por estructura de NVIDIA Omniverse Kit SDK / Kit Base Editor:
- ejecutables kit.exe y kit-sysalloc.exe;
- launchers omni.app.editor.base.bat, omni.app.dev.bat y otros BAT;
- apps\omni.app.editor.base.kit, apps\omni.app.editor.full.kit y otras configuraciones;
- directorios apps, base_project, dev, exts, extscache, extscore, extsPhysics, kernel, mdl, python, pythonapps, rendering-data, resources, scripts, site, snippets, stages y tests;
- VERSION, KIT_OVERVIEW.md y launcher.toml están presentes y deben leerse para precisar versión/branch/build.
- fechas visibles de archivos de instalación 2026-10-27; carpeta creada/modificada 2026-11-04.
C:\Omniverse existe pero el inventario no mostró contenido raíz ni ejecutables.

Conclusión: no descargar/instalar otra copia de Kit. La búsqueda anterior fue incompleta y el dictamen de ausencia de Kit quedó corregido. Proceder a inspeccionar texto de C:\OmniKit\VERSION, C:\OmniKit\KIT_OVERVIEW.md, C:\OmniKit\launcher.toml y el contenido de C:\OmniKit\omni.app.editor.base.bat; luego lanzar el editor existente con C:\OmniKit\omni.app.editor.base.bat desde PowerShell. Confirmar arranque real y compatibilidad con stage NG-DEMO-165. No sobrescribir ni modificar archivos SDK. C:\OmniKit debe mantenerse fuera del repo y del .venv.


## 19. Arranque demostrado de Kit Base Editor — 2026-11-29

El propietario verificó los archivos de C:\OmniKit:
- VERSION = 110.4.1-rc.1+production.7547.c3ee93d4.gl.
- KIT_OVERVIEW.md indica paquete Kit Kernel + Kit Base Editor y el launcher omni.app.editor.base.bat.
- Launcher C:\OmniKit\omni.app.editor.base.bat ejecuta kit.exe con apps/omni.app.editor.base.kit.
- Se ejecutó correctamente: & "C:\OmniKit\omni.app.editor.base.bat".
- Log registra omni.app.editor.base-110.4.1 startup, app ready, RTX ready, driver 616.56, D3D12, RTX 4060 Laptop GPU activa, PhysX 110.4.1 y extensiones USD/Hydra/RTX cargadas.
- También muestra Windows 11 Pro 26H2, Intel i7-14700HX, 20 cores / 28 threads, 16091 MB RAM total; 2225 MB RAM libre al iniciar Kit, 34111 MB page/swap total, 3824 MB libre.
- GPU integrada Intel UHD se omite como GPU RTX no compatible; la RTX 4060 queda activa. Esto no es por sí solo un error.
- Warning: Possible version incompatibility. Attempting to load carb::ujitso::IFactory with version v0.3 against v0.2; a pesar de ello el log terminó con app ready y RTX ready. Monitorizar y diagnosticar si provoca fallos reales; no ignorarlo si reaparece con errores posteriores.
- C:\OmniKit es la instalación válida existente. No descargar ni instalar otra distribución sin causa técnica.
- C: tiene 187.375 GB libres; el 0 GB previo fue un error de usar $disk.Free en lugar de $disk.FreeSpace.

**Límite de evidencia:** el log demuestra que Kit Base Editor y RTX arrancaron. No demuestra que el stage assets/digital-twin/ng-demo-165/ng_demo_165_blockout_v001.usda haya sido abierto ni validado. Próximo paso es cargarlo en Kit por File → Open, verificar viewport, Stage hierarchy, escala/unidades y logs, guardar una nueva revisión v002 sin sobrescribir v001.

## 20. Prompt maestro independiente de contingencia

Se generó fuera del repositorio el archivo descargable MASTER_PROMPT_NOMOYRA_GRID_TWIN_NG_DEMO_165.md (revisión 2026-11-29, 847 líneas, 6,884 palabras, SHA-256 1da1ac6b323ca78b949e3d29a4f68db02c34d034ba69f1fefb7f8278f0f9917f). Incluye misión, estado del sistema, Kit 110.4.1, estado Git, arquitectura, inventario NG-DEMO-165, controversia Eastron, requisitos CAD/ECAD, simulación, telemetría, seguridad, niveles de madurez, plan de sprints, pruebas, adquisición y primer paso.
El usuario debe conservarlo fuera del repo y volver a adjuntarlo/pegarlo al iniciar una nueva conversación. El documento no implica que se hayan implementado todavía la extensión de Kit, el modelo energético completo o las geometrías definitivas.

## 21. Evaluación de preparación actualizada

- Listo para empezar ahora: modelado y validación USD, ensamblaje visual, desarrollo de una Kit Extension, desarrollo de simulación energética y conexión en modo SIMULATED a interfaces ya disponibles.
- No acreditado todavía: apertura del stage NG-DEMO-165 en viewport; geometría final OEM; modelo físico cotejado; Kit extension integrada end-to-end; medición física; drivers OEM; commissioning.
- Hardware suficiente para iteración inicial moderada, pero 16 GB RAM dejan poco margen: con Kit recién arrancado el log mostraba 2225 MB libres. Limitar texturas, meshes, aplicaciones paralelas y caches; medir memoria en escenarios reales.
- No asumir que PhysX cargado significa modelo eléctrico/energético calculado: PhysX es para física de escena y mecánica; el balance energético se calcula en la capa de modelo separada.
- El PR #1 consultado sigue abierto/draft, pero su cuerpo histórico contiene una descripción antigua que marca DCM230-2 como rechazado. La fuente técnica actualizada es manifest/matrix/README: los dos puntos siguen HOLD por variante y cableado; no tratar el texto antiguo del PR como estado actual hasta corregirlo de forma coordinada.


## 22. Eliminación del backup local temporal — 2026-11-29

El propietario eliminó correctamente la carpeta exacta generada por el script de respaldo:
C:\Projects\NomoyraGridTwin_local_untracked_backup_20261129_150246
El comando Remove-Item se ejecutó dentro de la rama if y PowerShell imprimió "Carpeta de backup eliminada.". Los errores posteriores "elseif is not recognized" y "else is not recognized" ocurrieron porque el usuario introdujo esas cláusulas después de que el bloque if ya había terminado y ejecutado en la consola interactiva. Son errores de sintaxis/flujo de entrada de la consola y no revierten la eliminación ni implican daño al repositorio. No pedir que repita la eliminación.

El script scripts/LOCAL_UNTRACKED_BACKUP.ps1 y los archivos originales/untracked del repositorio no se borraron por esa acción. El inventario de archivos pendientes y de la carpeta preexistente C:\Projects\nomoyra-grid-twin-web sigue pendiente. Mantener una sola copia de trabajo activa en C:\Projects\NomoyraGridTwin; no crear más backups/clones ni duplicar apps.

## 23. Consolidación de aplicaciones web — corrección de comparación y decisión (2026-11-29)

El inventario local de C:\Projects\nomoyra-grid-twin-web se comparó incorrectamente contra apps/platform-web. Esa comparación no sirve para decidir duplicación: son dos productos diferentes.
- apps/platform-web es la consola de plataforma de lectura/gestión, con OIDC y vistas de sites/assets/devices/signals/measurements.
- apps/omniverse-streaming es el cliente React/Vite que conecta y muestra el stream WebRTC de una aplicación Kit, basado en @nvidia/ov-web-rtc.
- C:\Projects\nomoyra-grid-twin-web es el proyecto antiguo independiente del cliente WebRTC, no un duplicado de apps/platform-web.

La comparación correcta es C:\Projects\nomoyra-grid-twin-web ↔ C:\Projects\NomoyraGridTwin\apps\omniverse-streaming. En la rama remota feature/architecture-baseline-v0.2 se confirmó que apps/omniverse-streaming ya contiene:
- package.json y package-lock.json (120141 bytes), .npmrc, .oxlintrc.json, .prettierrc, eslint.config.js, index.html, tsconfig*.json, typedoc.json, vite.config.ts, CHANGELOG, LICENSE y README;
- src/main.tsx, src/index.css, src/config/streamConfig.ts;
- src/react-component/OVAppStreamConfig.ts, OVAppStreamer.tsx y StreamVideoElement.tsx;
- src/tests/register.cjs, sample.test.ts y streamConfig.test.ts;
- patches/typedoc+0.28.20.patch.
La raíz local apps/omniverse-streaming/public/ tiene favicon.svg e icons.svg y quedó reportada como untracked; son recursos del cliente y deben conservarse/incorporarse al repo, no confundirse con residuos.

Por tanto la app antigua es una copia separada/legacy del cliente streaming y el destino canónico de ese código es apps/omniverse-streaming. apps/platform-web debe conservarse como app distinta.

El inventario legacy también mostró node_modules, dist y docs HTML TypeDoc generados. Son artefactos regenerables, no fuente canónica. .dockerignore y Dockerfile son piezas de empaquetado Docker; no son requisito para Kit ni para ejecutar Vite en local y no justifican mantener una segunda raíz de proyecto. Si se requiere despliegue Docker en el futuro, definirlo dentro de apps/omniverse-streaming y probarlo contra el flujo canónico.

DECISIÓN: eliminar localmente C:\Projects\nomoyra-grid-twin-web después de que un script verifique que las rutas fuente esenciales existen en apps\omniverse-streaming. No borrar C:\Projects\NomoyraGridTwin, C:\OmniKit, apps/platform-web ni apps/omniverse-streaming. No clonar ni crear otra copia. El backup temporal ya se eliminó.
## 24. Consolidación local de la raíz web legacy — 2026-11-29 16:05

El propietario ejecutó satisfactoriamente el bloque de consolidación. La carpeta C:\Projects\nomoyra-grid-twin-web fue eliminada tras comprobar que todos los archivos esenciales listados del cliente de streaming existían en C:\Projects\NomoyraGridTwin\apps\omniverse-streaming. Se conservaron configuraciones .env si existían y no había conflicto. Posteriormente git status --short mostró sólo seis grupos untracked y ninguna eliminación/modificación tracked inesperada.

Única raíz activa: C:\Projects\NomoyraGridTwin. Aplicaciones separadas por responsabilidad, no duplicadas: apps/platform-web (consola de plataforma) y apps/omniverse-streaming (cliente WebRTC para Kit). Mantener C:\OmniKit como SDK externo al repo.

Los seis grupos locales aún pendientes de integración selectiva en Git:
- apps/omniverse-streaming/public/favicon.svg e icons.svg: recursos necesarios del cliente, conservar e incorporar.
- apps/platform-web/package-lock.json: lockfile npm para reproducibilidad, incorporar con package.json vigente.
- database/sql/01_grafana_reader_permissions.sql: script de permisos read-only de Grafana, mantener como SQL versionado; nunca autoejecutar sin revisar rol/esquema.
- diagrams/architecture/NG_Data_And_Command_Planes.svg y NG_System_Context.svg: exportaciones visuales de fuentes PlantUML existentes, conservar como artefactos de consulta.
- diagrams/uml/Nomoyra_Grid_Architecture.svg y Nomoyra_Grid_UML_Componentes_Arquitectura.puml: vista exportada y fuente editable de diagrama UML, conservar.
No se deben eliminar estos seis grupos como duplicados. Próximo paso local: `git add` explícito de esos archivos/rutas, revisión `git diff --cached --check` y commit específico; no usar `git add .`.

## 25. Corrección robusta del fallo v003 — 2026-11-29

El propietario ejecutó la versión inicial de patch_ng_demo_165_eastron_metadata_v003.py. Falló antes de crear v003 porque su asset_manifest.json local contiene el estado histórico LEGACY_BLOCKOUT_REJECTED_FOR_12V_SYSTEM, mientras que el manifest remoto vigente ya contiene LEGACY_ENVELOPE_VARIANT_NOT_CONFIRMED. La validación posterior reportó FileNotFoundError para v003 porque el patch no llegó a generar el stage. No fue un fallo de pxr ni de composición USD.

Se versiona una corrección robusta:
- assets/digital-twin/ng-demo-165/patch_ng_demo_165_eastron_metadata_v003.py: acepta estados geométricos históricos LEGACY_ como entrada, mantiene fail-closed para paths/keys duplicadas y medidores activos, genera asset_manifest_v003.json y ng_demo_165_engineering_assembly_v003_metadata_fix.usda. No sobrescribe asset_manifest.json, v001 ni v002.
- assets/digital-twin/ng-demo-165/validate_ng_demo_165_usd_v3.py: valida la cadena v003 → v002 → v001 y compara ambos DCM230 contra el manifest reconciliado v003.
- assets/digital-twin/ng-demo-165/test_ng_demo_165_metadata_reconciliation.py: pruebas unitarias puras de reconciliación de manifest, sin depender de pxr.
- docs/engineering/ng-demo-165-v003-metadata-and-architecture-alignment.md: causa raíz, ejecución y mapeo del UML 2 Component Wiring v1.0 a evidencia real.

Metadata final para ambos prims DCM230:
- geometryStatus = LEGACY_ENVELOPE_VARIANT_NOT_CONFIRMED
- selectionStatus = HOLD_OEM_VARIANT_RECONCILIATION_REQUIRED
- activeInSystem = false
- includedInCandidateConfiguration = true

El HOLD permanece: no hay aprobación de compra, cableado ni activación física. La familia DCM230 no se rechaza globalmente.

Pruebas ejecutadas al preparar los archivos: py_compile PASS y 5 pruebas unittest PASS. El entorno de autoría de esta actualización no dispone de pxr, por lo que la creación real del USD v003 y la validación de composición deben ejecutarse con el .venv existente del propietario, que ya ejecutó el builder y el validador anteriores.

El diagrama UML 2 Component Wiring v1.0 aportado se interpreta como arquitectura objetivo del producto general. No demuestra implementación completa de los modelos FV/BESS, forecasting, optimización, command service ni Kit extension. NG-DEMO-165 sigue siendo off-grid 12.8 V y read-only/offline-first; no habilitar control físico por el diagrama.
## 26. Validación local NG-DEMO-165 v003 — evidencia del propietario (2026-11-29)

El propietario ejecutó los scripts versionados desde el entorno virtual existente en la raíz C:\Projects\NomoyraGridTwin después de actualizar los archivos desde origin/feature/architecture-baseline-v0.2.

### Resultados observados en consola

- test_ng_demo_165_metadata_reconciliation.py: 5 pruebas ejecutadas, todas PASS.
- patch_ng_demo_165_eastron_metadata_v003.py: resultado CREATED_AND_REOPENED.
- Stage creado: ng_demo_165_engineering_assembly_v003_metadata_fix.usda.
- Manifest reconciliado: asset_manifest_v003.json.
- Composición abierta y verificada: v003 → v002 → v001.
- source_manifest_modified=false.
- v002_modified=false.
- v001_modified=false.
- geometry_modified=false.
- Dos DCM230 corregidos: geometryStatus LEGACY_ENVELOPE_VARIANT_NOT_CONFIRMED; selectionStatus HOLD_OEM_VARIANT_RECONCILIATION_REQUIRED; activeInSystem false; includedInCandidateConfiguration true.
- validate_ng_demo_165_usd_v3.py: 39 comprobaciones; 0 fallidas; 0 errores; 0 advertencias; resultado PASS.
- Los nueve activos del manifest existen, conservan sus assetKeys y tienen Gprim visibles (PV 43; MPPT 18; batería 8; inversor 18; cada DCM230 7; SDM120 6; DAQ 17; load bank 5).

### Alcance exacto de la aceptación

Queda aceptada la integridad estructural de la composición USD y la reconciliación semántica del manifest v003. No se declara aún aceptación visual en Omniverse Kit: falta inspeccionar viewport, Stage tree y Console con v003 abierto. Tampoco se declara CAD OEM, exactitud dimensional, validación física, commissioning ni control BESS/PCS habilitado.

La evidencia procede del log de ejecución local facilitado por el propietario el 29-11-2026 y no de una ejecución remota del runtime USD.
## 27. Paquete geométrico STEP NG-DEMO-165 — 2026-11-29

Se ha preparado el primer paquete reproducible de geometría CAD para los nueve assetKeys del stage NG-DEMO-165, más el módulo ESP32 como pieza independiente, riel DIN, backplate y ensamblaje de estudio. El ZIP descargable entregado en la conversación contiene 13 STEP, fuentes CadQuery, validador OpenCascade, registro de geometría, hashes, mapa de importación, registro de interfaces y NGEP-1.

Validación local del paquete: 13/13 STEP se reimportaron con OpenCascade; todos los B-rep son válidos, las dimensiones externas coinciden con los bounds declarados y los SHA-256 concuerdan con el registro. Esto acredita integridad CAD/intercambio y envolventes; no equivale a ajuste, fidelidad OEM ni liberación de fabricación.

NGEP-1 define G0 OEM exacto, G1 biblioteca exacta, G2 reconstrucción desde plano dimensionado, G3 reconstrucción medida, G4 envolvente y G5 concepto. Ningún G4/G5 pasa puertas mecánicas V2 ni fabricación V3.

Excepción importante MPPT: el STEP se orienta X=158 mm de ancho, Y=217 mm de alto, Z=56.5 mm de profundidad según dibujo de familia; el blockout v001 guarda X=217, Y=158, Z=56.5. No deformar ni rotar a ciegas: inspeccionar importación y resolver el transform del hijo en v004.

El STEP ESP32-S3 incluido es proxy paramétrico, no fichero OEM. Espressif lista un STEP oficial que debe descargarse desde el portal mediante DOWNLOAD_OEM_ESP32_STEP.ps1, comprobar su revisión/hash y revisar licencia antes de reemplazar el proxy.

Las dos posiciones DCM230 permanecen HOLD, inactivas, candidate-included. NG-DAQ y load bank permanecen G5. El ensamblaje completo es sólo layout study y todavía no se ha inspeccionado en Kit ni validado por colisiones, cableado, acceso, térmica o separaciones.

Se añadieron archivos fuente y workflow de GitHub Actions para reproducir STEP y validar sus B-rep en un runner separado; el workflow publica geometría generada en esta rama feature. La importación en USD debe crear v004 y preservar v001/v002/v003.
## 28. Publicación remota de los 13 STEP NG-DEMO-165 — 2026-11-29

Se ejecutó el workflow NG-DEMO-165 CAD STEP Build en GitHub Actions (run 46321500573), con resultado SUCCESS. El runner instaló CadQuery 2.8.0 en un entorno aislado, generó los 13 archivos STEP, los reimportó con OpenCascade y validó los B-rep, bounding boxes y SHA-256. Resultado del step_validation_report.json remoto: PASS, 13 assets, 13 passed, 0 failed.

Los 13 STEP quedaron versionados en assets/digital-twin/ng-demo-165/cad/step/ mediante el commit automático ed4da77eab6f960bb859cf942b6992bcbb9daf2c (build(ng-demo-165): publish validated STEP geometry). Esto incluye la composición de layout study NG-DEMO-165, piezas de activos, riel DIN y backplate.

Feature HEAD tras el build: ed4da77eab6f960bb859cf942b6992bcbb9daf2c. main continúa en 74bdd131df7e0335cb1689df1aea273f7c6e3a5d. PR #1 permanece abierto/draft/no-merge.

Alcance: validación de intercambio STEP/B-rep/bounds/hash únicamente. No equivale a exactitud de features no dimensionados, CAD OEM, colisiones/clearances, análisis térmico, integración visual en Kit ni release de fabricación. El siguiente artefacto USD debe ser v004 importando los STEP sobre v003 y preservando los prim paths/assetKeys.
## 29. Lanzamiento directo de STEP desde PyCharm a Nomoyra Kit — 2026-11-29

Se añadió un flujo directo desde la terminal integrada de PyCharm: launch_ng_demo_165_from_pycharm.ps1 archiva el subárbol CAD de un ref Git, obtiene el STEP del ensamblaje y usa repo.bat launch -n nomoyra.grid_twin.kit para arrancar la aplicación Kit propia de Nomoyra. Pasa --enable omni.kit.converter.hoops_core y --exec kit_convert_and_open_step.py. El script ejecutado dentro de Kit usa HoopsOptions/get_instance/create_converter_task, convierte STEP a una USD temporal y la abre con omni.usd.get_context().open_stage_async.

Este flujo no usa el Python .venv de Nomoyra para importar omni.*; utiliza el Python integrado de Kit. El preview queda en TEMP y no modifica v001/v002/v003 ni el working tree. Es el ensamblaje STEP de estudio, no v004. Después de su inspección visual debe prepararse v004 con los STEP bajo los prims originales y metadata/assetKeys conservados.

Si HOOPS core no está disponible, revisar el error real de registry/licencia/dependencia nativa. No sustituir por omni.kit.asset_converter: la documentación NVIDIA atribuye soporte STEP/IGES al backend HOOPS CAD Converter.
