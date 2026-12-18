# Perfiles de sistema y gemelos digitales

## 1. Perfiles físicos

| Perfil | Descripción | Alcance |
|---|---|---|
| NG-DEMO-165 | Demostrador doméstico con un módulo CSUN165-36M de 165 W declarado en posesión | Validar cadena de medida, adquisición, balance de baja potencia y modelos con datos reales. Topología, batería, PCS, carga y protecciones por confirmar |
| NG-OFFGRID-REF | Sistema aislado escalable con PV, conversión, BESS/BMS, distribución y cargas | Arquitectura de producto y validación de operación aislada; topología y dimensionamiento pendientes |
| NG-GRID-CONNECTED-REF | Variante futura conectada a red, con PCC, medidor bidireccional, protecciones y PCS compatible | Perfil separado; requiere diseño eléctrico y revisión regulatoria independiente |

El Documento Maestro define el primer demostrador como off-grid, mientras el manuscrito `Nomoyra_Grid_Avance_1_v2.tex` describe un sistema conectado a red. Hasta que el propietario resuelva formalmente la discrepancia, no se mezclan supuestos, cálculos ni topologías. El módulo de 165 W no limita la escalabilidad de la arquitectura.

## 2. Ocho gemelos digitales

| Gemelo | Entidad representada | Alcance del modelo/estado |
|---|---|---|
| PV Digital Twin | Módulos, strings, estructura, MPPT y canales ambientales | Conservar el modelo físico FV declarado tras auditar código, parámetros, unidades, dominio y validación |
| Inverter / PCS Digital Twin | Etapas de conversión, interfaz AC/DC y controlador OEM | Mapa de eficiencia, límites, rampas, estados, alarmas y feedback conforme a manual real |
| Battery / BESS Digital Twin | Celdas/módulos/rack, bus DC y gestión térmica | Modelo energético equivalente; SOC/SOH sólo con fuentes y métodos validados |
| BMS Digital Interface | Puerto, protocolo y firmware del BMS | Adaptador semántico, mapa versionado, calidad y estado de comunicación; no sustituye al BMS |
| Load Digital Twin | Carga, feeder, circuito y flexibilidad | Modelo específico según carga: perfil, impedancia, motor, estado o conmutación |
| Measurement & Acquisition | Instrumentos, transductores, DAQ, calibración y reloj | Escala, corrección, incertidumbre, muestras, timestamps, calidad y estado del canal |
| Supervisory Control Digital Twin | EMS, Command Service, Edge adapter y controlador OEM | Máquina de estados de propuesta, aprobación, validación, despacho, ACK y verificación |
| System Energy Twin | Site, topología, buses y relaciones entre activos | Balance energético con signos explícitos, pérdidas, residuales, energía, escenarios e incertidumbre |

## 3. Niveles de madurez

| Nivel | Nombre | Evidencia mínima |
|---|---|---|
| L0 | Geométrico | CAD/BIM/USD/GLB, dimensiones, jerarquía y asset_id verificados |
| L1 | Descriptivo | Datos reales sincronizados, timestamps, calidad y disponibilidad |
| L2 | Modelo/estimación | Parámetros calibrados, estimador, dominio de validez y residuales |
| L3 | Predictivo/híbrido | Predicción, escenarios y comparación medida/simulada con pruebas independientes |
| L4 | Control supervisado | RBAC, interlocks, protocolo OEM, lifecycle de comandos y HIL/FAT/SAT |

Una escena 3D estática sólo acredita L0. No acredita sincronización, predicción ni control.

## 4. Balance energético

La convención de signos debe fijarse en el contrato de cada señal y en la topología de site. Para el perfil off-grid, el balance conceptual es:

`P_{PV} + P_{BESS,dis} = P_{load} + P_{BESS,ch} + P_{loss}`

El perfil conectado a red añade importación/exportación en PCC sin doble conteo. No se debe aplicar la ecuación de un perfil a otro.

## 5. Estado de evidencia

La existencia de un documento, modelo declarado o configuración no demuestra despliegue. La auditoría debe inspeccionar código, artefactos, datos de entrada/salida, versiones, parámetros, reproducibilidad y pruebas. Los modelos PV y AutoGluon se auditan separadamente.


## 6. Fuentes meteorológicas y térmicas para NG-DEMO-165

La primera versión usa una estrategia digital-first:

- `SATELLITE_RADIATION`: GHI satelital Open-Meteo, variable `shortwave_radiation`, con resolución nativa y procedencia `ESTIMATED`. No es medición del sitio ni potencia eléctrica del PV.
- `NUMERICAL_WEATHER_FORECAST`: temperatura de aire 2 m, humedad relativa 2 m, nubosidad y viento de fuentes NWP, procedencia `FORECAST`.
- `PV_MODULE_BACK_TEMPERATURE`: opcional DS18B20 montado en backsheet, procedencia `MEASURED`; no es un sensor ambiental.
- La estación ambiental local (RH/temperatura de aire/viento/piranómetro) se difiere hasta que una validación del modelo demuestre que la diferencia microclimática con los productos remotos afecta materialmente al error.
- Vdc, Idc, Pdc y energía PV deben medirse localmente con instrumento adecuado; no se reconstruyen desde GHI.
- El adaptador Open-Meteo queda separado del baseline de AutoGluon/ERA5-Land. Integrar variables adicionales exige benchmark leakage-safe y validación out-of-sample.
