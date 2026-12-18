# NG-DEMO-165 — Baseline eléctrico definido y vinculación con Energy Systems Engine

**Estado documental:** BASELINE ELÉCTRICO DE REFERENCIA DEFINIDO PARA ENSAYO CONTROLADO.  
**No significa:** equipos comprados/poseídos en su totalidad, instalación ensamblada, energizada, comisionada o certificada.  
**Rama de referencia:** `feature/architecture-baseline-v0.2`.  
**Fecha de registro:** 2026-12-14.

## 1. Fuente oficial de selección

La herramienta usada para diseñar, dimensionar, seleccionar y verificar los equipos es **Energy Systems Engine (ESE)**:

- Repositorio: https://github.com/ValentinoAlvarado/energy-systems-engine
- Rama de referencia consultada: `feat/main`
- Aplicación desplegada: https://energy-systems-engine.streamlit.app/
- Caso NG-DEMO-165: `data/reference_cases/ng-demo-165/device_selection_baseline.json`
- Expediente del caso: `data/reference_cases/ng-demo-165/README.md`
- Secuencia de diseño: `docs/engineering/electrical_design_sequence.md`

ESE es la fuente de selección y verificación de ingeniería para el caso. Su baseline vigente registra `ENGINEERING_APPROVED_FOR_CONTROLLED_BENCH_TEST`. El alcance es el banco aislado de referencia NG-DEMO-165, no una instalación de campo genérica ni una interconexión a red.

## 2. Configuración eléctrica de referencia

Topología: FV aislado (off-grid), un módulo en 1S1P, batería LiFePO4 nominal 12,8 V/100 Ah, MPPT 20 A, inversor 500 W/220 VAC y carga patrón resistiva de 100 W para ensayos AC.

| Subsistema | Selección vigente ESE | Estado documental |
|---|---|---|
| Generación FV | CSUN CSUN165-36M, 165 W, 1 módulo | SELECTED; parámetros de ficha revisados; confirmar placa/revisión física |
| Regulación FV | EPEVER XTRA2210N-XDS2, 20 A, sistema 12/24 V | SELECTED; límites OEM revisados; confirmar sufijo/firmware/mapa de registros |
| Almacenamiento | Victron Energy Lithium SuperPack NG BAT512110740, 12,8 V/100 Ah, LiFePO4, BMS integrado | SELECTED; datos OEM revisados; confirmar unidad/firmware físicos |
| Conversión DC/AC | EPEVER IP500-12-Plus, 500 W continuos, 1000 W/5 s, 220 VAC según variante | SELECTED; datos OEM revisados; confirmar sufijo regional y protocolo |
| Medición AC | Eastron SDM120-M MID | SELECTED para medición AC monofásica de la carga patrón; confirmar variante, MID y mapa |
| Carga AC de referencia | Philips Stan 100 W / 220 V / E27 | SELECTED como carga de ensayo temporal, no perfil de consumo final |
| Cable FV | RHONA H1Z2Z2-K 6 mm² rojo/negro, SKU 292028/292029 | SELECTED en BOM; corte/longitud/instalación y cálculo final pendientes |
| Cable batería–inversor | Nexans H1Z2Z2-K 16 mm² (selección vigente del baseline ESE) | SELECTED; longitud, método de instalación, terminales y verificación final pendientes |
| Fusible principal BESS | Eaton Bussmann TJN100 Class T 100 A + portafusible TM30100-1CR | SELECTED según baseline; confirmar disponibilidad, montaje y coordinación física |
| Interruptor batería | Schneider Acti9 C60H-DC 2P 63 A curva C | SELECTED, pero HOLD de liberación hasta verificar curva/corriente de falla/coordinación |
| Seccionador batería | Offgridtec Battery Disconnect 2P, 100 A | SELECTED como candidato; verificar ratings DC, régimen de maniobra, bornes y montaje |
| Barras DC | Blue Sea Systems PN2300, 150 A DC, cubierta | SELECTED; falta rating de cortocircuito del conjunto y coordinación del sistema |
| Tablero AC | SOLERA/RHONA Indubox 8 módulos IP65/IK08 | SELECTED; confirmar SKU vigente y configuración interna |
| Cable AC L/N | Miguelez Barryflex H07V-K 1,5 mm² azul/marrón | SELECTED; longitud, método, protección y caída pendientes |
| Protección AC | Schneider Acti9 iC60H 2P 6 A curva C | SELECTED, pero HOLD de liberación hasta verificar corriente de falla limitada y tiempo de desconexión |
| Conductor PE | LAPP H07V-K 1G4 mm² verde/amarillo | SELECTED como conductor propuesto; confirmar esquema de tierra, ruta y terminaciones |
| Seccionador FV | IMO SI32-PEL64R-2, 2 polos PV DC | SELECTED; confirmar rating aplicable a la topología/ambiente y suministro local |
| Instrumentación DC | Medidores DC Eastron DCM230 | HOLD; no comprar ni cablear hasta resolver variante/SKU y rango mínimo con Eastron |
| Adquisición embebida | NG-DAQ-S3-R1 / ESP32-S3-WROOM-1-N16R8 como concepto | Arquitectura/concepto; PCB, aislamiento, buses y BOM no liberados |
| Temperatura de módulo | DS18B20 en backsheet, opcional | Ruta de firmware/adquisición disponible; instalación/calibración de sensor deben validarse |

**Nota sobre revisiones anteriores:** documentación y escenas previas del Twin pueden contener LiTech LP12100GB001, cables BESS de 10 mm², fusible MRBF y terminales RNB8-6S. No deben tratarse como la selección vigente sin reconciliación. El baseline ESE actual es la referencia de selección. Actualizar manifest, CAD/USD, BOM y documentación del Twin en una tarea de reconciliación no destructiva; conservar los registros previos como historial, no como configuración activa.

## 3. Qué está definido y qué queda por liberar

### Definido en ingeniería de referencia
- Perfil del sistema: banco fotovoltaico aislado NG-DEMO-165.
- Topología y rating nominal del caso: 1S1P, 165 Wp, batería 12,8 V/100 Ah, MPPT 20 A, inversor 500 W, carga patrón 100 W.
- Selección MPN de equipos principales y materiales candidatos.
- Datos OEM/datasheet, condiciones publicadas, ecuaciones ESE y criterio de verificación.
- Secuencia de potencia: FV → MPPT → BESS/DC bus → inversor → distribución AC/carga.
- Separación funcional de fusible, interruptor automático y seccionador.
- Requisitos de medición y adquisición, datos/protocolos y límites de autoridad de OEM.

### HOLD / tareas de cierre antes de energizar
- Verificar placas, sufijos, firmware, series y revisión exacta de equipos físicos.
- Confirmar protocolo y mapa de registros exacto de MPPT, inversor y BMS. No inferir Modbus operativo por presencia de RS-485/RJ45.
- Cerrar la medición DC: Eastron DCM230 mantiene HOLD por documentación/variante; buscar SKU alternativo validado si Eastron no confirma el rango requerido.
- Cerrar longitudes/rutas reales, método de instalación, temperatura, agrupamiento, caída de tensión y ampacidad corregida de conductores.
- Verificar corriente de falla prospectiva, ratings DC/AC, poder de corte, curva y coordinación temporal de protecciones.
- Cerrar esquema de puesta a tierra y protección de salida AC del inversor según manual y normativa aplicable; no asumir enlace N–PE.
- Definir ubicación, ventilación, envolvente, accesibilidad, segregación, cable bend-radius y layout mecánico.
- Liberar diseño NG-DAQ-S3-R1: esquema, BOM, revisión de aislamiento/EMC, ERC/DRC, test points, montaje y prueba.
- Confirmar existencia física, inspección, compra y stock; el estado SELECTED no prueba posesión.
- Ejecutar inspección, pruebas de continuidad/aislamiento/polaridad, puesta en servicio y commissioning por personal competente.

**No afirmar que el banco está ensamblado, energizado, comisionado ni certificado hasta que exista evidencia de esas actividades.**

## 4. Relación con Nomoyra Grid Shield

NG-DEMO-165 es el banco de ensayo de hardware para avanzar en el sistema embebido. Grid Shield es la aplicación de supervisión predictiva que se desarrollará encima de la infraestructura eléctrica existente.

La capa embebida debe:
- Adquirir señales disponibles del PV, MPPT, batería/BMS, inversor, medición y cargas.
- Consumir los pronósticos probabilísticos FV mediante un contrato versionado.
- Estimar estado energético, déficit futuro y reserva dinámica.
- Ejecutar primero en modo read-only/shadow y validar su política en simulación/SIL/HIL.
- Preparar actuación únicamente sobre salidas o ramales secundarios explícitamente aprobados; no modificar MPPT, BMS o lazos rápidos del inversor.

El baseline eléctrico permite desarrollar contratos, simuladores y lógica host-side mientras se cierran los HOLD físicos. No es necesario esperar el commissioning para programar y probar el núcleo supervisor con señales sintéticas/replay.

## 5. Vínculos entre repositorios

### Energy Systems Engine
- Código: https://github.com/ValentinoAlvarado/energy-systems-engine
- Aplicación: https://energy-systems-engine.streamlit.app/
- Fuente de selección: `data/reference_cases/ng-demo-165/device_selection_baseline.json`
- Caso y BOM: `data/reference_cases/ng-demo-165/README.md`
- Secuencia de cálculo: `docs/engineering/electrical_design_sequence.md`

ESE es el motor de ingeniería para diseño, dimensionamiento, selección y verificación. No es el controlador embebido ni el gemelo digital.

### Nomoyra Grid Twin
- Plataforma: https://github.com/ValentinoAlvarado/NomoyraGridTwin
- Rama de trabajo: `feature/architecture-baseline-v0.2`
- Expediente y CAD/USD del demostrador: `assets/digital-twin/ng-demo-165/`
- Arquitectura de adquisición: `docs/architecture/measurement-acquisition-requirements.md`
- Control supervisado: `docs/architecture/supervisory-control.md`
- Estado de implementación: `docs/architecture/implementation-status.md`
- Roadmap: `docs/engineering/implementation-roadmap.md`

Regla de consistencia: cuando ESE cambie el baseline de selección, actualizar el snapshot del Twin y dejar un registro de reconciliación con hash/commit de origen. No copiar manualmente valores de una versión vieja ni mantener dos configuraciones activas incompatibles.

## 6. Instrucciones para futuras sesiones de ChatGPT/Codex

1. Leer este documento y el baseline vigente de ESE antes de tocar NG-DEMO-165.
2. Usar como fuente de selección la rama ESE `feat/main` y el archivo `device_selection_baseline.json`, comprobando siempre el commit de referencia.
3. Tratar `ENGINEERING_APPROVED_FOR_CONTROLLED_BENCH_TEST` como autorización de diseño para ensayo controlado, no como permiso automático para energizar.
4. Mantener los estados SELECTED, SELECTED_HOLD, HOLD, comprado, poseído, instalado, probado y comisionado separados.
5. Reconciliar la discrepancia LiTech/Victron y los cambios de materiales de forma no destructiva entre ESE y el manifest/USD del Twin.
6. No cerrar medición DC hasta resolver el Eastron DCM230 o elegir instrumento DC alternativo demostrado.
7. No inventar registros Modbus, pinouts, ratings, valores de protección, estados de salida, tamaños de conductor ni parámetros OEM.
8. Seguir desarrollando Grid Shield con modelo de planta y datos sintéticos mientras se cierran las verificaciones físicas.
9. Mantener actualizados ambos repositorios y registrar el commit ESE del que deriva el snapshot de selección.

**Conclusión:** la configuración eléctrica de referencia de NG-DEMO-165 está definida para el banco de ensayo controlado mediante ESE. La liberación física completa sigue sujeta a los HOLD y verificaciones indicados. Esto permite avanzar ahora con el software embebido, la simulación y la integración de telemetría sin afirmar un commissioning inexistente.
