"""Fail-closed screenshot recognition entry point.

Game-specific computer-vision adapters must return a validated payload before
it can be sent to the browser. Until calibrated against real screenshots,
this module intentionally refuses to invent board states.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any


SUPPORTED_TASKS = {"tetra", "trap", "calc", "flower"}


@dataclass
class RecognitionResult:
    ok: bool
    data: dict[str, Any] | None = None
    message: str = ""


def recognize(task: str, image_bytes: bytes) -> RecognitionResult:
    if task not in SUPPORTED_TASKS:
        return RecognitionResult(False, message=f"Задача «{task}» пока не поддерживается сервером.")
    if not image_bytes:
        return RecognitionResult(False, message="Получен пустой скриншот.")
    # Recognition must be calibrated per game. Returning fabricated cells would
    # overwrite the user's current board, so unknown images are rejected.
    return RecognitionResult(
        False,
        message=(
            "Сервер получил изображение, но распознавание этой игры ещё не "
            "откалибровано. Данные не применены. Нужен эталонный скриншот "
            "этого экрана для настройки распознавателя."
        ),
    )
