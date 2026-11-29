# Estado de implementación y evidencia

**Corte documental:** 29-11-2026.  
Este registro separa lo observado en el repositorio, lo probado localmente y lo que sólo está diseñado o declarado.

## 1. Evidencia verificada en el repositorio

| Elemento | Evidencia | Lo que no demuestra |
|---|---|---|
| Base NVIDIA Kit | `source/apps/nomoyra.grid_twin.kit`, `nomoyra.grid_twin_streaming.kit`, tooling Repo/Packman | No demuestra extensiones específicas de producto ni commissioning de Kit |
| Escena 3D | `assets/scenes/nomoyra_grid_twin_v001.usda` | No demuestra un gemelo sincronizado ni un modelo validado |
| WebRTC client | React/TypeScript, `OVAppStreamer`, `StreamVideoElement`, SDK NVIDIA | No demuestra conectividad remota, robustez de red ni integración con un backend |
| Contrato de streaming | Configuración en `src/main.tsx` y configuración por entorno introducida después | Requiere ejecutar pruebas nuevas y conectar a una instancia Kit real |
| Tests previos | Un test smoke inicial | No verifica SDK/WebRTC, reconexión ni señalización |
| Configuración de compilación | Vite, TypeScript, package lock y patch TypeDoc | No equivale a validación de despliegue de producción |

## 2. Pruebas locales reportadas antes de la configuración por entorno

El propietario ejecutó en Windows, dentro de la carpeta original y luego en `apps/omniverse-streaming`:

- Node.js 24.22.2 y npm 11.19.1.
- `npm ci`: 198 paquetes instalados; 0 vulnerabilidades reportadas por npm.
- `npm test`: 1 prueba smoke pasada.
- `npm run build`: compilación Vite exitosa.
- Vite reportó un chunk JavaScript de 807,78 kB minificado (241,33 kB gzip), por encima del aviso de 500 kB.

Estas pruebas se ejecutaron antes de añadir `resolveStreamSettings` y sus pruebas unitarias. Deben repetirse después de sincronizar el nuevo commit.

## 3. Declarado en documentación, pendiente de inspección

| Elemento | Estado real de evidencia |
|---|---|
| Modelo físico FV existente | Declarado; falta inspección de código, parámetros, interfaz y validación |
| Forecast AutoGluon-TimeSeries | Declarado/documentado en manuscrito; falta auditoría del artefacto, datos, reproducibilidad, API y despliegue |
| PostgreSQL/Mosquitto/Grafana instalados | Servicios locales reportados; no demuestra esquema canónico ni conexión integrada |
| Backend/API/ingesta/servicios Twin Core | No se ha verificado código propio en este repositorio |
| Adquisición física/Edge adapters | No se han verificado drivers, mapas OEM, buffer ni commissioning |
| Hardware M&A | Requisitos pendientes; no existe SKU/BOM aprobados |
| PCS/BESS/BMS | Sin selección aprobada en la revisión |
| Control supervisado Option B | Decisión arquitectónica; no implementación física verificada |
| HIL/FAT/SAT | Evidencia de pruebas pendiente |

## 4. Condición para declarar una capacidad implementada

Una capacidad sólo pasa a IMPLEMENTED cuando hay código versionado, configuración reproducible, pruebas automatizadas pertinentes, evidencia de ejecución y contrato de interfaz documentado. Las capacidades que interactúan con hardware requieren además manual/mapa OEM aplicable, pruebas de commissioning y V&V del sistema.

Los diagramas, archivos de configuración, carpetas, modelos CAD y especificaciones no acreditan por sí solos una función ejecutable.
