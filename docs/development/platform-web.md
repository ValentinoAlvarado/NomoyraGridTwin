# Desarrollo — Platform Web

**Aplicación:** `apps/platform-web` · **Estado:** consola inicial de consulta (read-only), revisión 0.1.

## Alcance

- Health API/DB.
- Selección de site dentro de los scopes del token.
- Inventario Site/Asset/Device/Signal.
- Últimos 200 MeasurementEvents.
- Calidad, procedencia, timestamp y protocolo.
- Sin endpoints de escritura, consignas, comandos ni actuación.

## Requisitos

Node.js 20+, npm 10+. Platform API en marcha, `APP_ENV=development` y base PostgreSQL de desarrollo.

## Ejecución

Desde la raíz del repositorio, en PowerShell:

```powershell
cd apps/platform-web
Copy-Item .env.example .env
npm install
npm run build
npm run dev
```

Abre `http://127.0.0.1:5173`. Configura `VITE_PLATFORM_API_BASE_URL` si la API está en otra URL. La variable VITE sólo contiene URL pública; nunca pongas tokens/secretos ahí.

La API en desarrollo permite CORS sólo para `http://127.0.0.1:5173` y `http://localhost:5173`. Fuera de development, configura `CORS_ALLOWED_ORIGINS` con orígenes exactos y separados por coma. No uses wildcard con bearer authentication.

## Autenticación

La consola requiere token RS256 real emitido por el IdP, con issuer/audience/exp/iat/sub/tenant_id/roles/site_ids aceptados por Platform API. La pantalla tiene entrada manual temporal para desarrollo; el bearer vive sólo en memoria React y se pierde al recargar o desconectar. OIDC Authorization Code + PKCE es el siguiente trabajo de autenticación, después de seleccionar y configurar el IdP real.

No almacenar tokens en localStorage, sessionStorage, cookies o repositorio. No usar tokens mock para acceder a la DB local.

## Validación

```powershell
npm run build
```

GitHub Actions valida el typecheck y build en Windows y Ubuntu. Falta browser E2E contra el IdP seleccionado y el API local.

## Seguridad y alcance

La UI sólo invoca GET. No es una HMI, no implementa mandos, no escribe en PCS/BESS/BMS y no reemplaza el viewer remoto WebRTC.
