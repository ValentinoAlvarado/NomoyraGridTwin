# Hoja de captura del sitio y equipos — Nomoyra Grid Twin

**Documento:** NG-ENG-DATA-001  
**Revisión:** 0.1 · 29-11-2026  
**Estado:** plantilla de levantamiento; no constituye diseño eléctrico ni autorización de intervención.

Esta hoja captura evidencia para cerrar G0–G3 del `docs/engineering/implementation-roadmap.md`. Completar sólo con información conocida. Escribir `DESCONOCIDO` cuando no se tenga el dato; no estimar placas, ratings ni protecciones. Adjuntar fotografías legibles y datasheets/manuales con fabricante, modelo y revisión.

## A. Perfil y objetivo del sistema

| Campo | Dato / evidencia |
|---|---|
| Perfil seleccionado | [ ] NG-DEMO-165 (por confirmar)  [ ] NG-OFFGRID-REF  [ ] NG-GRID-CONNECTED-REF  [ ] simulación únicamente |
| Objetivo del ensayo/producto | |
| Sitio/ambiente | Interior / exterior / techo / patio / otro: |
| Tipo de red disponible | Aislado / monofásico / trifásico / desconocido |
| Tensión y frecuencia nominal de suministro (si aplica) | |
| Tierra/puesta a tierra disponible y evidencia | |
| Ubicación y restricciones de montaje | |
| Restricciones de seguridad/acceso | |
| Documento que resuelve discrepancia off-grid/grid-connected | |

No se deben mezclar topologías o cálculos de los perfiles off-grid y grid-connected. Si el perfil no está decidido, mantener los cálculos como escenarios separados.

## B. Generación fotovoltaica

| Campo | Dato |
|---|---|
| Fabricante / modelo | CSUN / CSUN165-36M (declarado; verificar placa) |
| Potencia nominal Pmax (W) | 165 W (nominal declarado; verificar datasheet) |
| Voc (V) / coeficiente térmico Voc | |
| Vmp (V) | |
| Isc (A) | |
| Imp (A) | |
| Coeficientes térmicos Pmax/Voc/Isc | |
| Fusible serie máximo / tensión máxima de sistema | |
| Dimensiones / peso | |
| Orientación / inclinación / azimut | |
| Sombreado / obstáculos / horizonte | |
| Temperatura ambiente esperada / ventilación | |
| Fuente digital meteorológica prevista | Open-Meteo / ERA5-Land / otra: |
| Coordenadas exactas para consulta meteorológica | |
| Inclinación/azimut del módulo y horizonte para conversión POA | |
| Datasheet y revisión | |

Adjuntar fotografía frontal, parte posterior y placa, si es legible. No asumir que Voc/Vmp o Isc/Imp se pueden deducir de la potencia nominal.

## B.1. Fuentes meteorológicas digitales

La primera versión del demostrador no requiere comprar una estación ambiental. Registrar:
- Coordenadas reales del módulo/site, no las coordenadas de ejemplo del CLI.
- Fuente elegida para GHI satelital, modelo, resolución, intervalo y demora.
- Fuentes NWP/reanálisis para temperatura 2 m, RH 2 m, nubosidad y viento.
- Licencia/condiciones del proveedor y método de atribución.
- Intervalo temporal y zona horaria usada para alinear GHI, meteorología y potencia FV.
- Inclinación/azimut y sombreado medidos antes de solicitar o derivar GTI.

GHI satelital es covariable estimada, no señal `MEASURED` de un instrumento local. La temperatura 2 m y la humedad provienen de productos meteorológicos NWP/reanálisis, no necesariamente del satélite. La medición posterior DS18B20 es una señal local de temperatura del módulo y puede usarse para validación térmica. Los sensores locales de ambiente quedan diferidos hasta que una validación del modelo demuestre que son necesarios.

## C. Equipos de conversión y almacenamiento

Completar una fila por equipo. No seleccionar sustitutos aún.

| Rol | Fabricante y modelo exactos | Firmware/revisión | Rating/placa | Manual/datasheet |
|---|---|---|---|---|
| MPPT/controlador de carga | | | | |
| Inversor/PCS | | | | |
| Batería/módulo/rack | | | | |
| BMS | | | | |
| Medidor/instrumento | | | | |
| Gateway/DAQ existente | | | | |
| Protecciones/otros | | | | |

Para batería/BESS añadir, si aplica:

| Parámetro | Dato |
|---|---|
| Química | |
| Tensión nominal / mínima / máxima | |
| Capacidad (Ah) / energía nominal y utilizable (kWh) | |
| Corriente máxima continua de carga/descarga | |
| Corriente pico y duración | |
| Ventana SOC autorizada | |
| Temperaturas y límites de operación | |
| Límites dinámicos y faults reportados por BMS | |
| Protocolo, interfaz física, velocidad, terminación | |
| Manual BMS, firmware y mapa de registros | |

Para PCS/inversor añadir, si aplica:

| Parámetro | Dato |
|---|---|
| Topología AC/DC y modo de operación | |
| Tensión/fases/frecuencia AC | |
| Potencia nominal y overload (duración) | |
| Rango MPPT / tensión DC / corriente máxima | |
| Eficiencia y curva disponible | |
| Rampas, modos, estados y alarmas | |
| Interfaz y protocolo de lectura | |
| ¿Admite comandos remotos? ¿En qué manual/revisión? | |
| Registros escribibles, límites, ACK y remote-enable | |

El soporte de escritura remota debe quedar como `NO VERIFICADO` hasta localizar evidencia OEM explícita. Nunca probar escrituras a registros desconocidos.

## D. Cargas y demanda

Una fila por carga/feeder. Adjuntar placa y manual cuando existan.

| Carga | Fabricante/modelo | V/fases | W o VA | Corriente | Arranque/inrush | Ciclo/horario | Prioridad |
|---|---|---|---:|---:|---|---|---|
| | | | | | | | |
| | | | | | | | |
| | | | | | | | |

Datos adicionales:
- Simultaneidad máxima conocida:
- Cargas críticas y tiempo máximo de interrupción:
- Perfil diario/semanal disponible:
- Cargas inductivas, motores o fuentes con inrush:
- ¿Habrá calentador, bomba, refrigeración, electrónica u otra carga dinámica?:
- Evidencia de medición existente:

No dimensionar PCS/BESS usando sólo la suma de potencias nominales; deben revisarse arranque, simultaneidad, autonomía y perfil temporal.

## E. Levantamiento de tableros, protecciones y cableado

Sólo registrar lo que pueda observarse sin abrir equipos energizados ni retirar cubiertas.

| Elemento | Fabricante/modelo/placa | Rating visible | Ubicación | Fotografía/archivo |
|---|---|---|---|---|
| Tablero/caja | | | | |
| Interruptor principal | | | | |
| Protección DC FV | | | | |
| Protección batería | | | | |
| Protección AC/cargas | | | | |
| SPD/pararrayos (si existe) | | | | |
| Barra PE/puesta a tierra | | | | |
| Conductores/terminales visibles | | | | |
| Seccionamiento/emergencia | | | | |

No inferir calibres ni ratings por color o apariencia. Las pruebas, apertura de tableros, medición de cortocircuito, continuidad de tierra, aislamiento y verificación de protecciones requieren personal competente e instrumentos adecuados.

## F. Measurement Point Schedule — una fila por señal

Rellenar una fila separada por cada canal o magnitud. Rangos, precisión y frecuencia se justifican por cálculo, datasheet, fenómeno y uso; no se copian de un ejemplo genérico.

| ID provisional | Activo | Magnitud | AC/DC/fase | Sentido positivo | Unidad | Mín/Máx esperado | Precisión/incertidumbre objetivo | Resolución | Frecuencia/ancho de banda | Interfaz |
|---|---|---|---|---|---|---|---|---|---|---|
| PV-DC-V | PV / MPPT | Voltaje | DC | | V | | | | | |
| PV-DC-I | PV / MPPT | Corriente | DC | | A | | | | | |
| BESS-DC-V | BESS | Voltaje | DC | | V | | | | | |
| BESS-DC-I | BESS | Corriente bidireccional | DC | carga/descarga: | A | | | | | |
| PCS-AC-V | PCS | RMS voltaje | | | V | | | | | |
| PCS-AC-I | PCS | RMS corriente | | | A | | | | | |
| PCS-P | PCS | Potencia activa | | import/export: | W | | | | | |
| LOAD-P | Feeder/carga | Potencia activa | | consumo/generación: | W | | | | | |
| ENV-TMOD | PV | Temperatura de módulo | N/A | | °C | | | | | |
| ENV-GPOA | PV | Irradiancia en plano | N/A | | W/m² | | | | | |

Para cada punto completar también:
- Método de medida y cadena sensor/transductor/instrumento:
- Categoría de medición, tensión de trabajo y sobretensión aplicable:
- Aislamiento, common-mode y método de instalación:
- EMC, IP, temperatura y entorno:
- Calibración/certificado/fecha/vencimiento:
- Timestamp de dispositivo, adquisición Edge y recepción:
- Calidad y procedencia permitidas:
- Register-map version / escala / offset / endianess:
- Canal de diagnóstico, desconexión y condición stale:

Los puntos PCC/import-export sólo aplican al perfil conectado a red. No añadirlos al perfil aislado sin topología documentada.

## G. Enclosure y disposición mecánica

| Restricción | Medida/evidencia |
|---|---|
| Espacio disponible (ancho × alto × profundidad) | |
| Superficie/estructura de montaje | |
| Distancias y rutas de cableado | |
| Separación física potencia/control/batería | |
| Ventilación y disipación | |
| Temperatura, humedad, polvo, agua, UV y corrosión | |
| Acceso de mantenimiento y reemplazo | |
| Peso máximo soportado | |
| Restricciones de perforación/anclaje | |

La zonificación preliminar control/potencia/batería es conceptual. El layout final requiere ratings, distancias, ventilación, protección, mantenimiento y revisión de seguridad.

## H. Paquete documental a adjuntar

- [ ] Datasheet y placa del módulo FV.
- [ ] Manual/datasheet/firmware del MPPT.
- [ ] Manual/datasheet/firmware del PCS/inversor.
- [ ] Manual de batería y BMS, protocolo y register map.
- [ ] Datasheets de medidores/transductores/DAQ existentes.
- [ ] Placas de cargas y perfiles de operación.
- [ ] Unifilar existente o fotografías generales autorizadas.
- [ ] Medidas del lugar y fotografías del entorno.
- [ ] Certificados de calibración disponibles.
- [ ] Manuscrito/documento que define perfil conectado o aislado.

## I. Registro de dudas y desviaciones

| ID | Dato pendiente o contradicción | Evidencia requerida | Responsable | Estado |
|---|---|---|---|---|
| D-01 | Perfil físico inicial y discrepancia off-grid/grid-connected | decisión formal / documento maestro | | OPEN |
| D-02 | Cargas, potencia pico y autonomía | placas y perfil de demanda | | OPEN |
| D-03 | Topología DC-coupled o híbrida | rangos MPPT/PCS/batería y SLD | | OPEN |
| D-04 | Química, tensión y capacidad BESS | manual y requisitos de autonomía | | OPEN |
| D-05 | Rango/precisión/frecuencia por punto | Measurement Point Schedule | | OPEN |
| D-06 | Gateway/protocolo/buffer | modelos, manuales, mapa y test | | OPEN |
| D-07 | Capacidad de mando OEM | manual, mapa escribible, ACK y límites | | OPEN |

## J. Regla de aprobación

La hoja pasa a `REVIEW READY` cuando los datos tienen evidencia adjunta y las contradicciones están marcadas. Sólo pasa a `APPROVED FOR DESIGN` después de revisión de ingeniería. La compra/BOM, diseño constructivo y puesta en servicio requieren sus propias aprobaciones.