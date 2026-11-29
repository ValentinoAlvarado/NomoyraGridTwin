# Desarrollo del cliente Omniverse Streaming

## Alcance

`apps/omniverse-streaming` es un cliente React/TypeScript basado en `@nvidia/ov-web-rtc`. Presenta e interactúa con una aplicación Kit transmitida. No es el frontend principal de gestión energética ni implementa la telemetría OT o el control BESS/PCS.

## Requisitos

- Node.js >= 20
- npm >= 10
- Chromium
- Aplicación Kit configurada para streaming
- Servidor de señalización accesible desde el navegador

## Configuración local (PowerShell)

```powershell
cd apps/omniverse-streaming
Copy-Item .env.example .env
npm ci
npm test
npm run build
npm run dev
```

El servidor de señalización local predeterminado en desarrollo es `127.0.0.1`. Para otro equipo, establece `VITE_OMNI_SIGNALING_SERVER` con la dirección/host que el SDK de streaming de Kit espera y que el navegador pueda alcanzar.

Variables:
- `VITE_OMNI_SIGNALING_SERVER`: host/dirección del signaling server. Obligatoria para compilación de producción.
- `VITE_OMNI_STREAM_WIDTH`: ancho del stream; valor predeterminado 1920.
- `VITE_OMNI_STREAM_HEIGHT`: alto del stream; valor predeterminado 1080.
- `VITE_OMNI_STREAM_FPS`: frecuencia objetivo; valor predeterminado 60.

Las variables `VITE_*` quedan expuestas en el bundle del cliente. No almacenar tokens, passwords, claves privadas ni secretos.

## Validación disponible

El módulo pasó localmente `npm ci`, `npm test` (el test inicial era sólo smoke test) y `npm run build` el 29-11-2026, antes de añadir la configuración por entorno. La conexión real con Kit, los escenarios remotos de red y la producción aún requieren pruebas. El bundle original medía 807,78 kB minificado y Vite avisó que superaba 500 kB; el tamaño debe volver a medirse y analizarse después de los cambios.

## Licencias y registros privados

Se conserva el `.npmrc` que define el registry público y el registry NVIDIA para `@nvidia/ov-web-rtc`. No añadas credenciales al archivo ni al repositorio. Revisa los términos NVIDIA y licencias de terceros antes de redistribuir.
