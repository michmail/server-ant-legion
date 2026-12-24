# Ant Legion Helper — Server

Backend service for the Ant Legion Helper project.

## Status

Initial scaffold. Game-specific recognition and solving modules will be added after the source game files and representative screenshots are reviewed.

## Requirements

- Python 3.11+
- Docker (optional)

## Run locally

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\\Scripts\\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Open `http://127.0.0.1:8000/health` for the health check and `http://127.0.0.1:8000/docs` for the API docs.

## Run with Docker

```bash
docker build -t ant-legion-server .
docker run --rm -p 8000:8000 ant-legion-server
```

## Planned modules

- Image input validation
- Board and piece recognition (OpenCV)
- Separate solver modules for each mini-game
- Structured hint responses for the Android client

No game-specific solver is considered complete until it is tested against supplied game screenshots and expected moves.
