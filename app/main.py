from __future__ import annotations

import base64
import binascii
import os
from datetime import datetime, timezone
from typing import Any

from fastapi import FastAPI, Header, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from PIL import Image, UnidentifiedImageError
from io import BytesIO

from app.recognition.pipeline import recognize, SUPPORTED_TASKS
from app.recognition.contracts import validate_sort, validate_trap, validate_tetra, validate_flower, validate_calc
from app.solvers.sort import solve_sort
from app.solvers.trap import solve_trap_avoid, solve_trap_create
from app.solvers.tetra import solve_tetra
from app.solvers.flower import analyze_flower
from app.solvers.calc import calculate_buff
from app.solvers.hex import solve_hex

MAX_IMAGE_BYTES = 6 * 1024 * 1024
MAX_BODY_BYTES = 9 * 1024 * 1024
API_TOKEN = os.getenv("API_TOKEN", "").strip()

LICENSE_DEADLINE = datetime(2026, 12, 28, 10, 0, 0, tzinfo=timezone.utc)

def _check_license() -> None:
    if datetime.now(timezone.utc) >= LICENSE_DEADLINE:
        raise HTTPException(
            status_code=403,
            detail="Срок тестирования приложения завершён."
        )

app = FastAPI(
    title="Ant Legion Helper API",
    version="1.0.0",
    description="Deterministic screenshot-recognition backend for Ant Legion Helper.",
)

origins = [x.strip() for x in os.getenv("CORS_ORIGINS", "*").split(",") if x.strip()]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins if origins != ["*"] else ["*"],
    allow_credentials=False,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["Content-Type", "Authorization", "X-Device"],
)


def _check_token(authorization: str | None) -> None:
    if API_TOKEN and authorization != f"Bearer {API_TOKEN}":
        raise HTTPException(status_code=401, detail="Неверный или отсутствующий токен.")

@app.get("/")
async def root() -> dict[str, Any]:
    return {
        "name": "Ant Legion Helper API",
        "version": "1.0.0",
        "status": "online",
        "recognition": "calibration-required",
        "health": "/health",
    }


@app.get("/capabilities")
async def capabilities() -> dict[str, Any]:
    return {
        "tasks": sorted(SUPPORTED_TASKS),
        "recognition_calibrated": False,
        "payload_validation": True,
        "solvers": {
            "sort": "/solve/sort",
            "trap": "/solve/trap",
            "tetra": "/solve/tetra",
            "flower": "/solve/flower",
            "calc": "/solve/calc",
            "hex": "/solve/hex",
        },
    }


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok", "service": "server-ant-legion"}


@app.get("/license/status")
async def license_status() -> dict[str, Any]:
    now = datetime.now(timezone.utc)
    active = now < LICENSE_DEADLINE
    return {
        "status": "active" if active else "expired",
        "allowed": active,
        "server_time": now.isoformat(),
        "expires_at": LICENSE_DEADLINE.isoformat(),
        "timezone": "Europe/Moscow",
    }


@app.post("/")
async def recognize_image(
    request: Request,
    authorization: str | None = Header(default=None),
    x_device: str | None = Header(default=None),
) -> dict[str, Any]:
    _check_token(authorization)
    _check_license()

    raw = await request.body()
    if len(raw) > MAX_BODY_BYTES:
        raise HTTPException(status_code=413, detail="Запрос слишком большой.")

    try:
        payload = await request.json()
    except Exception as exc:
        raise HTTPException(status_code=400, detail="Ожидается JSON-запрос.") from exc

    if not isinstance(payload, dict) or payload.get("v") != 1:
        raise HTTPException(status_code=400, detail="Неподдерживаемая версия запроса.")
    task = payload.get("task")
    if not isinstance(task, str) or not task or len(task) > 40:
        raise HTTPException(status_code=400, detail="Не указана задача игры.")

    encoded = payload.get("image")
    if not isinstance(encoded, str) or not encoded:
        raise HTTPException(status_code=400, detail="Не передано изображение.")
    if len(encoded) > ((MAX_IMAGE_BYTES + 2) // 3) * 4 + 16:
        raise HTTPException(status_code=413, detail="Изображение слишком большое.")

    try:
        image_bytes = base64.b64decode(encoded, validate=True)
    except (binascii.Error, ValueError) as exc:
        raise HTTPException(status_code=400, detail="Некорректное base64-изображение.") from exc
    if not image_bytes or len(image_bytes) > MAX_IMAGE_BYTES:
        raise HTTPException(status_code=413, detail="Изображение пустое или превышает лимит.")

    try:
        with Image.open(BytesIO(image_bytes)) as image:
            if image.format not in {"JPEG", "PNG", "WEBP"}:
                raise HTTPException(status_code=415, detail="Поддерживаются JPEG, PNG и WebP.")
            image.verify()
    except HTTPException:
        raise
    except (UnidentifiedImageError, OSError) as exc:
        raise HTTPException(status_code=415, detail="Файл не является корректным изображением.") from exc

    result = recognize(task, image_bytes)
    if not result.ok:
        return {"kind": "done", "message": result.message}
    return {"kind": "reading", **(result.data or {})}


@app.post("/solve/sort")
async def solve_sort_request(
    payload: dict[str, Any], authorization: str | None = Header(default=None)
) -> dict[str, Any]:
    _check_token(authorization)
    _check_license()
    try:
        clean = validate_sort(payload)
        return solve_sort(clean["flasks"], clean["capacity"])
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post("/solve/trap")
async def solve_trap_request(
    payload: dict[str, Any], authorization: str | None = Header(default=None)
) -> dict[str, Any]:
    _check_token(authorization)
    _check_license()
    try:
        clean = validate_trap(payload)
        if clean["mode"] == "create":
            return solve_trap_create(clean["opened"], clean["scheme"], clean.get("types"))
        return solve_trap_avoid(clean["opened"])
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post("/solve/tetra")
async def solve_tetra_request(
    payload: dict[str, Any], authorization: str | None = Header(default=None)
) -> dict[str, Any]:
    _check_token(authorization)
    _check_license()
    try:
        clean = validate_tetra(payload)
        return solve_tetra(clean["board"], clean["pieces"])
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post("/solve/flower")
async def solve_flower_request(
    payload: dict[str, Any], authorization: str | None = Header(default=None)
) -> dict[str, Any]:
    _check_token(authorization)
    _check_license()
    try:
        clean = validate_flower(payload)
        if "board" not in clean:
            raise ValueError("Для поиска комбинаций нужна расстановка 35 клеток board.")
        return analyze_flower(clean["board"])
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post("/solve/calc")
async def solve_calc_request(
    payload: dict[str, Any], authorization: str | None = Header(default=None)
) -> dict[str, Any]:
    _check_token(authorization)
    _check_license()
    try:
        clean = validate_calc(payload)
        return calculate_buff(clean)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post("/solve/hex")
async def solve_hex_request(
    payload: dict[str, Any], authorization: str | None = Header(default=None)
) -> dict[str, Any]:
    _check_token(authorization)
    _check_license()
    try:
        return solve_hex(payload)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
