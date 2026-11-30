# Nomoyra Grid Twin — Omniverse Streaming Client

This module is a React/TypeScript client based on NVIDIA's `@nvidia/ov-web-rtc` library. It renders and interacts with a remotely streamed Omniverse Kit application.

**Scope boundary:** this is the remote 3D streaming client. It is not the main Nomoyra energy-management frontend, telemetry ingestion service, digital-twin backend or BESS/PCS command interface.

## Prerequisites

- Node.js 20 or newer.
- npm 10 or newer.
- Chromium-based browser.
- A running Omniverse Kit application configured for streaming.
- A signaling server reachable from the browser.

## Local development (PowerShell)

```powershell
Copy-Item .env.example .env
npm ci
npm test
npm run build
npm run dev
```

Open the Vite address shown in the terminal (normally `http://localhost:5173`).

## Stream configuration

Configure the following variables in `.env`:

| Variable | Purpose | Default |
|---|---|---|
| `VITE_OMNI_SIGNALING_SERVER` | Signaling server address/host expected by the installed NVIDIA SDK | `127.0.0.1` in development; required in production |
| `VITE_OMNI_STREAM_WIDTH` | Stream width | `1920` |
| `VITE_OMNI_STREAM_HEIGHT` | Stream height | `1080` |
| `VITE_OMNI_STREAM_FPS` | Target frames per second | `60` |

For a browser on a different computer, `127.0.0.1` refers to the browser's own computer, not the Kit host. Use the signaling address that is reachable from the browser and supported by the Kit streaming deployment.

In a production-built application, initialization displays a clear configuration error when `VITE_OMNI_SIGNALING_SERVER` was not set at build time. Vite `VITE_*` values are embedded in browser assets; never place secrets in them.

## Validation

```powershell
npm ci
npm test
npm run build
```

The tests cover environment parsing and defaults. They do not replace an end-to-end WebRTC connection test against a running Kit application.

## Operational boundaries

- WebRTC carries the remote rendered session. It is not the OT telemetry bus.
- Telemetry and events use their own platform interfaces (e.g. MQTT and REST/event APIs).
- Commands to BESS/PCS must pass through the independently designed API, authorization, constraint validation, Command Service and Edge Command Adapter. This client has no direct actuator interface.

## NVIDIA and third-party licensing

The `.npmrc` preserves the NVIDIA package registry mapping for `@nvidia/ov-web-rtc`. Do not add authentication tokens or passwords to the tracked file. Review NVIDIA Omniverse terms and third-party dependency licenses before distribution.
