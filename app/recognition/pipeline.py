"""Fail-closed screenshot recognition entry point."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from app.recognition.contracts import (
    validate_adv, validate_amber, validate_calc, validate_flower, validate_legacy, validate_sort, validate_tetra, validate_trap, validate_hex,
)

VALIDATORS = {
    "tetra": validate_tetra,
    "trap": validate_trap,
    "calc": validate_calc,
    "flower": validate_flower,
    "sort": validate_sort,
    "hex": validate_hex,
    "adv": validate_adv,
    "amber": validate_amber,
    "legacy": validate_legacy,
}
SUPPORTED_TASKS = set(VALIDATORS)


@dataclass
class RecognitionResult:
    ok: bool
    data: dict[str, Any] | None = None
    message: str = ""


def validate_recognized_payload(task: str, data: Any) -> dict[str, Any]:
    """Validate recognizer output against the browser's documented input contract."""
    validator = VALIDATORS.get(task)
    if validator is None:
        raise ValueError(f"Задача «{task}» пока не поддерживается сервером.")
    return validator(data)


def recognize(task: str, image_bytes: bytes) -> RecognitionResult:
    if task not in SUPPORTED_TASKS:
        return RecognitionResult(False, message=f"Задача «{task}» пока не поддерживается сервером.")
    if not image_bytes:
        return RecognitionResult(False, message="Получен пустой скриншот.")
    # Image-to-state recognition is deliberately postponed until reference
    # screenshots are supplied and each game's visual layout is calibrated.
    return RecognitionResult(
        False,
        message=(
            "Сервер получил изображение, но распознавание этой игры ещё не "
            "откалибровано. Данные не применены. Нужен эталонный скриншот "
            "этого экрана для настройки распознавателя."
        ),
    )
