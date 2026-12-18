# Desarrollo — Platform Web

**Aplicación:** `apps/platform-web` · **Estado:** consola de consulta (read-only), revisión 0.2.

## Alcance

- Health API/DB.
- Selección de site según el scope del token.
- Inventario Site/Asset/Device/Signal.
- Últimos 200 MeasurementEvents por site con calidad, procedencia y timestamps.
- Sin endpoints de escritura, consignas ni actuación.

## Ejecución

Desde la raíz:

```powershell
cd apps/platform-web
Copy-Item .env.example .env
npm install
npm run build
npm run dev
```

La UI abre en `http://127.0.0.1:5173`. API base: `VITE_PLATFORM_API_BASE_URL`. La API development permite CORS sólo para `127.0.0.1:5173` y `localhost:5173`; en otros entornos se requiere `CORS_ALLOWED_ORIGINS` exacto, sin wildcard.

## OIDC Authorization Code + PKCE

La consola incluye soporte genérico OIDC con `oidc-client-ts` 3.5.0. Configura en local `.env`:

- `VITE_OIDC_AUTHORITY`: issuer/authority del proveedor.
- `VITE_OIDC_CLIENT_ID`: registro de aplicación pública.
- `VITE_OIDC_REDIRECT_URI`: URI exacta registrada, normalmente `http://127.0.0.1:5173/` en local.
- `VITE_OIDC_POST_LOGOUT_REDIRECT_URI`: URI de retorno al cerrar sesión.
- `VITE_OIDC_SCOPE`: por defecto `openid profile`.

Registra esas URI exactas en el IdP. La aplicación es public client: no client secret. El flujo utiliza Authorization Code con PKCE. El access token y objeto de usuario quedan en almacenamiento volátil en memoria; `sessionStorage` sólo conserva el estado temporal/code verifier para completar la redirección. Silent renew está deshabilitado, por lo que al recargar se requiere autenticación de nuevo. No hay refresh token persistente.

Si OIDC no está configurado, la UI expone una entrada manual para token breve de desarrollo. No usar mock tokens; el API valida RS256, issuer, audience, exp, tenant, roles y site_ids.

## Seguridad

La UI sólo llama GET. No contiene POST, Command Service ni interfaces de control físico. Nunca guardes secretos, private keys, client secrets o JWTs en variables `VITE_*` ni en el repositorio.
