# Client integration guide

This document prepares the existing Ant Legion Helper browser client for the backend.
The client repository is intentionally read-only; make client-side changes only after
the repository owner explicitly authorizes them.

## Deployed API

- Base URL: `https://server-ant-legion.onrender.com`
- Health: `GET /health`
- Capabilities: `GET /capabilities`
- OpenAPI UI: `/docs`
- Screenshot protocol: `POST /`
- Deterministic solver routes: see the capabilities response.

## Existing browser-client contract

The current `ai-helper.js` reads `window.ALH_CONFIG.ai` and optionally
`window.ALH_CONFIG.aiToken` from `site-config.js`.

It sends a JSON request to the base URL:

```json
{
  "v": 1,
  "task": "tetra",
  "fmt": "data",
  "goal": "auto",
  "step": 1,
  "recent": [],
  "image": "<base64 JPEG>"
}
```

Headers:
- `Content-Type: application/json`
- `X-Device: <browser-generated device identifier>`
- `Authorization: Bearer <token>` only when `aiToken` is configured.

The browser client expects one of these response envelopes:

- `{ "kind": "reading", ...validated task data }` — the page applies the returned
  data using `window.ALH_AI_APPLY` (the calculator has a built-in fallback).
- `{ "kind": "done", "message": "..." }` — no data is applied; the message is shown.

The server deliberately returns `kind: done` for screenshots until visual recognition
has been calibrated. Do not treat a successful HTTP response or health check as proof
that screenshot recognition is operational.

## Current task coverage mismatch

The existing browser helper's `SERVER_TASKS` allowlist currently enables:
- `tetra`
- `trap`
- `calc`
- `flower`

The backend also exposes deterministic `POST /solve/sort` and `POST /solve/hex`
routes, but the current screenshot helper does not enable or call those routes.
Do not add `sort` or `hex` to the browser allowlist until the corresponding page
has an apply handler and a deliberate client-side integration.

## Deployment configuration

When client integration is authorized, the site configuration must point
`ALH_CONFIG.ai` to the base URL above. Keep `aiToken` empty if the backend's
`API_TOKEN` environment variable is unset.

If `API_TOKEN` is configured on the host, the exact same secret must be supplied
to the client through its approved configuration mechanism. Never commit secrets
to source control or include them in screenshots, chat messages, or public URLs.

For production, set the Render `CORS_ORIGINS` environment variable to the exact
origin(s) serving the client (scheme + hostname, no path), rather than leaving
the wildcard default. Keep `API_TOKEN` in Render's secret environment settings.

## Safe integration sequence

1. Confirm `GET /health` returns `{"status":"ok","service":"server-ant-legion"}`.
2. Confirm `GET /capabilities` lists the expected task routes.
3. Review request and response schemas in `/docs` before calling solver endpoints.
4. Calibrate screenshot recognition per game using representative screenshots and
   validated expected states. Until then, screenshot requests correctly fail closed.
5. Only after explicit authorization, configure the browser client's API base URL.
6. Test one supported game at a time and verify that the page's apply handler accepts
   the exact response fields before enabling broader use.

## Current readiness

- Backend is deployed and health-checked.
- Request validation and deterministic solver routes are present.
- Screenshot recognition is not calibrated.
- Browser-client configuration has not been changed.
- No paid AI service is required by this integration.
