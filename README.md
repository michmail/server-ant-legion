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

## Run locally

```bash
python -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Health: `GET /health`; API info: `GET /`; capabilities: `GET /capabilities`.

Available deterministic game endpoints:\n- `POST /solve/sort` — flask sorting.\n- `POST /solve/trap` — trap avoidance hint.\n- `POST /solve/tetra` — sequential placements for up to three Tetra pieces.\n- `POST /solve/flower` — board combination and bonus analysis.\n- `POST /solve/calc` — troop training time/buff calculation.\n- `POST /solve/hex` — best move in the hex tile-merging game.\n\nThe deterministic flask solver is available at `POST /solve/sort`. Send JSON with `flasks` (arrays ordered bottom-to-top) and optional `capacity` (default 4). Colors use the client's `a`–`n` codes. The response contains moves as `[from_index, to_index, count]`. Unknown (`?`) cells are not solvable by this endpoint.

## Deployment

A Render Blueprint is provided in `render.yaml`. Create a new Web Service from this repository and deploy the blueprint. Once deployed, its service URL is the client API URL. The existing site configuration is intentionally not changed; its owner must enter that URL in `ALH_CONFIG.ai` to enable the client button.

## Recognition status

The protocol, validation layer, and deterministic solvers for sort (including hidden-color reveal), trap avoidance, Tetra, flower combinations, troop calculator, and hex tile merging are implemented. Screenshot recognition is deliberately fail-closed until game-specific image fixtures and calibration are available. No external/paid AI service is used. A successful health check does not mean screenshot recognition is complete.
