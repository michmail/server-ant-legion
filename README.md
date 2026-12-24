# Ant Legion Helper — backend

API backend for the existing Ant Legion Helper client. The client repository is read-only; all backend work lives here.

## Client contract

The current client sends `POST /` with JSON:
`{ v: 1, task, fmt: "data", goal: "auto", step: 1, recent: [], image: "<base64 JPEG>" }`
and optional `Authorization: Bearer ...` and `X-Device` headers.

Responses follow the existing client envelope:
- `{ "kind": "reading", ...task fields... }` only when a recognizer can produce a validated result.
- `{ "kind": "done", "message": "..." }` when the screenshot cannot be safely interpreted.

Never return guessed board cells: the client applies `kind: reading` directly to the live game.

## Browser client integration

See [docs/CLIENT_INTEGRATION.md](docs/CLIENT_INTEGRATION.md) for the existing browser request/response contract, current task coverage, deployment settings, and safe integration sequence. The browser client repository remains unchanged.

## Run locally

```bash
python -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Health: `GET /health`; API info: `GET /`; capabilities: `GET /capabilities`.

Available deterministic game endpoints:
- `POST /solve/sort` — flask sorting.
- `POST /solve/trap` — trap hint in `avoid` or `create` mode (schemes 1–8).
- `POST /solve/tetra` — sequential placements for up to three Tetra pieces.
- `POST /solve/flower` — board combination and bonus analysis.
- `POST /solve/calc` — troop training time/buff calculation.
- `POST /solve/hex` — best move in the hex tile-merging game.

The deterministic flask solver is available at `POST /solve/sort`. Send JSON with `flasks` (arrays ordered bottom-to-top) and optional `capacity` (default 4). Colors use the client's `a`–`n` codes. The response contains moves as `[from_index, to_index, count]`. When `?` is present, the endpoint returns moves up to the first reveal of a hidden color; after updating the color, submit the state again to continue solving.

## Recognition status

The protocol, validation layer, and deterministic solvers for sort (including hidden-color reveal), trap avoid/create, Tetra, flower combinations, troop calculator, and hex tile merging are implemented. Screenshot recognition is deliberately fail-closed until game-specific image fixtures and calibration are available. No external/paid AI service is used. A successful health check does not mean screenshot recognition is complete.

The public Flower Board helper page provides three preloaded 35-cell arrangements. They are stored in `tests/fixtures/flower_public_reference.json` and used by `tests/test_public_flower_fixtures.py` as deterministic solver regression cases. These are structured reference states, **not game screenshots** and **not OCR calibration data**. The fixture records its public source URL and provenance.

## Security and deployment configuration

`API_TOKEN` is optional for local development. When configured, all POST endpoints require `Authorization: Bearer <API_TOKEN>`. Set it as a secret environment variable in the hosting dashboard; do not commit the token. `CORS_ORIGINS` accepts a comma-separated allowlist of client origins; the default `*` is intended only for initial testing.
