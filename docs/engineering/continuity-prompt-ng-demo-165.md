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
- feature HEAD remoto: bdbe7d6198636350427a8b2c2a95e035db43e3a7.
- main HEAD: 74bdd131df7e0335cb1689df1aea273f7c6e3a5d.
- PR #1: open, draft, merged=false.
Estos valores son históricos: consultar el HEAD real de la rama, main y PR en GitHub antes de modificar nada.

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

### Medición DC — decisión pendiente crítica
- Dos puntos inicialmente previstos: salida PV/entrada MPPT y rama de batería; candidatos de medidor Eastron.
- Hay dos documentos OEM con información que parece corresponder a variantes/órdenes diferentes:
  1. Datasheet de la serie DCM230 (2024): https://www.eastrongroup.com/eastrongroup/2024/08/10/eastrondcm230dinrailmounteddcpowerandenergymetersdatasheet.pdf. Indica que DCM230-2 tiene alimentación auxiliar 9–40 V DC y entrada de tensión de medida 5–1000 V DC; entradas de shunt 75/60/45 mV.
  2. Manual DCM230-2 (2025): https://www.eastron-meters.com/eastron-meters/2025/09/03/dcm230user%C2%A0manual%C2%A0v2.0.pdf. Lista DCM230-2-150 con tensión 100–1000 V DC; otras variantes de corriente aparecen sin rango de medida de tensión en la tabla, y la especificación general indica mínimo 100 V DC.
- No concluir que todo DCM230-2 es válido ni que todo DCM230-2 es inválido. Hay que enviar ambos documentos a Eastron y pedir una respuesta vinculada al código de pedido completo, revisión y número de serie/modelo de cada aparato.
- El producto de la familia DCM230 sin sufijo tiene página OEM que anuncia 5–1000 V DC, shunts 75/60/45 mV y RS485 Modbus RTU: https://www.eastrongroup.com/product/dc-energy-meter/din-rail-single-load-dc-energy-meter-51000v-dc-rs485-modbus-dlt645.html
- No comprar ni cablear los medidores hasta que Eastron confirme por escrito la tensión mínima medida, auxiliar 9–40 V DC (si es esa variante), shunt/escala, cableado positivo/negativo, dimensiones y mapa Modbus que corresponda exactamente al SKU.
- Los dos prims existentes siguen en USD como proxies históricos, con estado de selección en HOLD; no marcarlos como rechazados en bloque ni como instalados.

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

- FreeCAD 1.1.4: https://freecad.github.io/Website/download/ — parametric CAD, STEP. LGPL-2.0-or-later para el software; cada asset de biblioteca tiene licencia separada.
- KiCad 10.0.8 Windows: https://www.kicad.org/download/windows/ — esquemáticos, PCB, footprints, STEP de montaje, ERC/DRC.
- NVIDIA CAD-to-USD AIF Pipeline Samples: https://nvidia-omniverse.github.io/aif-pipeline-samples/get-started/cad-to-usd-workflow.html — conversión, validación, optimización, metadatos y connection points; GUI y CLI. Comprobar compatibilidad del Composer/Kit y mantener entorno CLI independiente.
- Espressif ESP32-S3-WROOM-1: STEP oficial del módulo y datasheet.
- TI ISOW1412: hoja técnica y certificados OEM.
- IDTA AAS submodels: https://industrialdigitaltwin.org/en/content-hub/submodels — evaluar 02003 Technical Data, 02005 Simulation Models, 02006 Digital Nameplate, 02008 Time Series Data, 02011 Hierarchical Structures/BOM.
- pvlib-python: https://pvlib-python.readthedocs.io/en/stable/ — benchmark físico PV; no sustituir el modelo actual sin comparación.
- OpenEMS: https://docs.openems.io/ — patrones EMS/driver, referencia y gap analysis, no reemplazo automático.
- LibreSolar: https://github.com/LibreSolar — referencia abierta de hardware/firmware MPPT/BMS; no asumir drop-in replacement certificado.
- TraceParts y bibliotecas CAD: la descarga gratuita no implica licencia libre o derecho a redistribuir. Guardar licencia por archivo/asset. Usar STEP OEM primero y reconstrucción controlada como alternativa.

## 7. Proveedores locales identificados (verificar antes de comprar)

- EPEVER Perú / REGE IMPORT SAC: https://www.epeversolarperu.com/ — directorio del proveedor publica Calle 20 Mz X Lt 16 Urb. Coopip, SMP; Av. Argentina 344 Int. L26–28; teléfonos +51 998 343 708 / 977 361 711 / 991 771 057. Confirmar autorización vigente, SKU, stock, garantía y factura al cotizar.
- Villacontrol SAC: https://villacontrolperu.com/ — PCB fabrication, SMD/THT assembly, diseño, servicios y contacto; Ca. Las Ortigas Mz D6 Lt 9, Santa Anita; +51 982 051 853. Cotizar después de tener Gerber/ODB++, BOM, CPL, planos y DFM.
- ISYCOM Perú: listing local en Jr. Azángaro 1011, Lima; +51 990 479 782; confirmar entidad, catálogo, stock y ratings.
- DELCOMP: Jirón Belisario Flores 134, Lince; +51 1 497 5622; segunda cotización para PCB/ensamble; verificar capacidad, lotes y plazos.
Estos proveedores no tienen stock confirmado de los modelos exactos ni precios cotizados. No afirmar existencia en almacén.

## 8. Documentos y entregables de adquisición en repositorio

- assets/digital-twin/ng-demo-165/asset_manifest.json
- assets/digital-twin/ng-demo-165/asset_acquisition_matrix.json
- assets/digital-twin/ng-demo-165/ng_demo_165_blockout_v001.usda
- assets/digital-twin/ng-demo-165/README.md
- docs/engineering/digital-twin-3d-asset-pipeline.md
- docs/engineering/ng-demo-165-open-cad-and-twin-closure.md
- docs/engineering/ng-demo-165-acquisition-dossier.md
- docs/engineering/ng-demo-165-rfq-templates.md
- docs/engineering/local-working-tree-preservation.md

No reemplazar estos documentos a ciegas: fetch y sha antes de update_file.

## 9. Orden obligatorio de ejecución

1. Leer este prompt y verificar estado real de GitHub/PR/rama/local working tree.
2. Preservar y revisar untracked; no limpiar ni add indiscriminado.
3. Recoger fotografías de nameplates/seriales del panel, MPPT, batería, inversor y medidores disponibles.
4. Enviar RFQ al fabricante/distribuidor con solicitudes concretas de SKU, CAD, manuales, map/register, revisiones y stock; guardar respuestas.
5. Reconciliar Eastron DCM230-2 con documentos de 2024 y 2025 antes de seleccionar medidor.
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
