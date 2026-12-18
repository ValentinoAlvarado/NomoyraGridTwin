# Nomoyra Grid Twin — Product Platform Web

Read-only React/TypeScript console for Platform API. It is deliberately separate from `apps/omniverse-streaming`: WebRTC is the remote Kit session viewer, not the product operations interface.

## Current scope

- API liveness/readiness state.
- Authenticated site selection.
- Site, Asset, Device and Signal inventory.
- Last 200 normalized MeasurementEvents per site, including quality, provenance and acquisition timestamp.
- No write routes, command forms, actuator access or BESS/PCS setpoint controls.

OIDC Authorization Code + PKCE is supported through `oidc-client-ts` as a public browser client. Configure authority, client_id and exact redirect URI in local `.env`. The access token/user object stays in volatile in-memory storage and disappears on page reload. `sessionStorage` is used only for the temporary authorization transaction/code verifier needed across the redirect; it does not persist the access token. If OIDC is not configured, the UI retains a manual short-lived bearer entry for local development only. No client secret is shipped to the browser.

## Local development

From repository root:

```powershell
cd apps/platform-web
Copy-Item .env.example .env
npm install
npm run typecheck
npm run build
npm run dev
```

Vite binds to `http://127.0.0.1:5173`. Platform API development CORS allows localhost/127.0.0.1 on that port only when `APP_ENV=development`. For non-development deployments, configure the exact comma-separated `CORS_ALLOWED_ORIGINS` allowlist in the API environment. Never use wildcard origins with bearer authentication.

Configure `VITE_PLATFORM_API_BASE_URL` to the API origin. Vite `VITE_*` variables are public browser configuration; never place passwords, JWTs or private keys in them.

## OIDC configuration\n\nSet `VITE_OIDC_AUTHORITY`, `VITE_OIDC_CLIENT_ID`, `VITE_OIDC_REDIRECT_URI`, `VITE_OIDC_POST_LOGOUT_REDIRECT_URI` and optionally `VITE_OIDC_SCOPE` in local `.env`. Register the redirect and post-logout URLs with the chosen identity provider. The library defaults to Authorization Code + PKCE; silent renewal is disabled because access tokens are intentionally volatile.\n\n## Authentication claims

Platform API expects a real RS256 token with issuer, audience, expiry, subject, `tenant_id`, `roles` and `site_ids`. Read-only users require one of the API's registry/measurement read roles and a permitted site scope. No mock identity or development bypass is included.

## Operational limits

- The UI displays server-reported events; it does not claim data is fresh merely because the page is open.
- It does not calculate SOC/SOH, PV production, dispatch recommendations or system energy balance in the browser.
- It does not expose command plane operations.
- The System Energy Balance kernel is a separate Twin Core service and is not yet connected to this UI.
