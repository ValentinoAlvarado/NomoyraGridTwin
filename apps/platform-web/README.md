# Nomoyra Grid Twin — Product Platform Web

Read-only React/TypeScript console for Platform API. It is deliberately separate from `apps/omniverse-streaming`: WebRTC is the remote Kit session viewer, not the product operations interface.

## Current scope

- API liveness/readiness state.
- Authenticated site selection.
- Site, Asset, Device and Signal inventory.
- Last 200 normalized MeasurementEvents per site, including quality, provenance and acquisition timestamp.
- No write routes, command forms, actuator access or BESS/PCS setpoint controls.

The bearer token is held in React memory only and cleared on disconnect/page reload. It is never written to localStorage, sessionStorage, cookies or Vite environment variables. The current development entry uses a manually supplied short-lived token because no concrete OIDC provider configuration has yet been approved. Replace this temporary entry with the selected OIDC authorization-code flow before production.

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

## Authentication claims

Platform API expects a real RS256 token with issuer, audience, expiry, subject, `tenant_id`, `roles` and `site_ids`. Read-only users require one of the API's registry/measurement read roles and a permitted site scope. No mock identity or development bypass is included.

## Operational limits

- The UI displays server-reported events; it does not claim data is fresh merely because the page is open.
- It does not calculate SOC/SOH, PV production, dispatch recommendations or system energy balance in the browser.
- It does not expose command plane operations.
- The System Energy Balance kernel is a separate Twin Core service and is not yet connected to this UI.
