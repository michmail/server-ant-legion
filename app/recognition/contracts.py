"""Validated response contracts for Ant Legion Helper game tools.

These validators do not perform screenshot recognition. They make it safe to
accept future recognizer output without sending malformed states to the site.
"""
from __future__ import annotations

from typing import Any
import math


BOARD_MARKS = set("1#Xx0.")
FLOWER_COLORS = {"white", "blue", "purple", "yellow", "red"}
TROOP_TYPES = {"scout", "fighter", "shooter"}
SORT_COLORS = set("abcdefghijklmn?")


def _matrix(value: Any, rows: int, cols: int, field: str, marks: set[str]) -> list[str]:
    if not isinstance(value, list) or len(value) != rows:
        raise ValueError(f"{field}: ожидалось {rows} строк.")
    result: list[str] = []
    for row in value:
        text = "".join(str(x) for x in row) if isinstance(row, list) else str(row)
        if len(text) != cols or any(ch not in marks for ch in text):
            raise ValueError(f"{field}: неверная строка поля.")
        result.append(text)
    return result


def validate_tetra(data: Any) -> dict[str, Any]:
    if not isinstance(data, dict):
        raise ValueError("tetra: ответ должен быть объектом.")
    board = data.get("board")
    if isinstance(board, str):
        board = [board[i:i + 9] for i in range(0, len(board), 9)]
    board = _matrix(board, 9, 9, "board", BOARD_MARKS)
    pieces = data.get("pieces")
    if not isinstance(pieces, list) or len(pieces) != 3:
        raise ValueError("tetra: нужны ровно три фигуры.")
    clean = []
    for piece in pieces:
        if not isinstance(piece, list) or not piece or len(piece) > 5:
            raise ValueError("tetra: неверная матрица фигуры.")
        rows = [str(x) for x in piece]
        width = len(rows[0])
        if not 1 <= width <= 5 or any(len(row) != width or set(row) - set("#1Xx0.") for row in rows):
            raise ValueError("tetra: неверные клетки фигуры.")
        clean.append(rows)
    return {"board": board, "pieces": clean}


def validate_trap(data: Any) -> dict[str, Any]:
    if not isinstance(data, dict):
        raise ValueError("trap: ответ должен быть объектом.")
    opened = data.get("opened")
    if isinstance(opened, str):
        opened = [opened[i:i + 5] for i in range(0, len(opened), 5)]
    opened = _matrix(opened, 5, 5, "opened", BOARD_MARKS)
    mode = str(data.get("mode", "avoid")).lower()
    if mode not in {"create", "avoid"}:
        raise ValueError("trap: режим должен быть create или avoid.")
    result: dict[str, Any] = {"opened": opened, "mode": mode}
    if mode == "create":
        scheme = data.get("scheme")
        if not isinstance(scheme, int) or isinstance(scheme, bool) or not 1 <= scheme <= 8:
            raise ValueError("trap: некорректный номер схемы.")
        result["scheme"] = scheme
        types = data.get("types")
        if types is not None:
            result["types"] = _matrix(types, 5, 5, "types", {"a", "t", "e"})
    return result


def validate_flower(data: Any) -> dict[str, Any]:
    if not isinstance(data, dict):
        raise ValueError("flower: ответ должен быть объектом.")
    result: dict[str, Any] = {}
    counts = data.get("counts")
    if counts is not None:
        if not isinstance(counts, dict):
            raise ValueError("flower: counts должен быть объектом.")
        clean_counts = {}
        for color, count in counts.items():
            if color not in FLOWER_COLORS or isinstance(count, bool) or not isinstance(count, int) or not 0 <= count <= 35:
                raise ValueError("flower: некорректное количество цветов.")
            clean_counts[color] = count
        result["counts"] = clean_counts
    board = data.get("board")
    if board is not None:
        if isinstance(board, str):
            board = list(board)
        if not isinstance(board, list) or len(board) != 35:
            raise ValueError("flower: доска должна содержать 35 клеток.")
        if any(not (cell is None or isinstance(cell, str) and cell in FLOWER_COLORS | {"", "."}) for cell in board):
            raise ValueError("flower: неизвестный цвет клетки.")
        result["board"] = [None if cell in {"", ".", None} else cell for cell in board]
    unit = data.get("unit")
    if unit is not None:
        if unit not in TROOP_TYPES:
            raise ValueError("flower: неизвестный тип войск.")
        result["unit"] = unit
    if not result:
        raise ValueError("flower: нет распознанных данных.")
    return result


def validate_calc(data: Any) -> dict[str, Any]:
    if not isinstance(data, dict):
        raise ValueError("calc: ответ должен быть объектом.")
    result: dict[str, Any] = {}
    if "troop" in data:
        troop = str(data["troop"]).lower()
        aliases = {"shooter": "archer", "стрелок": "archer", "боец": "fighter",
                   "разведчик": "scout", "носильщик": "carrier"}
        troop = aliases.get(troop, troop)
        if troop not in {"fighter", "archer", "scout", "carrier"}:
            raise ValueError("calc: неизвестный тип войск.")
        result["troop"] = troop
    if "mode" in data:
        if data["mode"] not in {"buff", "time"}:
            raise ValueError("calc: неизвестный режим.")
        result["mode"] = data["mode"]
    if "tier" in data:
        if isinstance(data["tier"], bool) or not isinstance(data["tier"], int) or not 1 <= data["tier"] <= 13:
            raise ValueError("calc: уровень должен быть от 1 до 13.")
        result["tier"] = data["tier"]
    numeric = {"buildTimeSec", "food", "leaves", "water", "mushrooms", "speedupHours", "powerBuff"}
    for key in numeric & data.keys():
        value = data[key]
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or value < 0:
            raise ValueError(f"calc: некорректное значение {key}.")
        result[key] = value
    if not result:
        raise ValueError("calc: нет распознанных данных.")
    return result



def validate_adv(data: Any) -> dict[str, Any]:
    if not isinstance(data, dict):
        raise ValueError("adv: ответ должен быть объектом.")
    enemies = data.get("enemies")
    if not isinstance(enemies, list) or len(enemies) != 9:
        raise ValueError("adv: нужно распознать 9 позиций строя.")
    allowed = {"", "scout", "fighter", "shooter"}
    clean = [str(x).strip().lower() for x in enemies]
    if any(x not in allowed for x in clean):
        raise ValueError("adv: неизвестный тип муравья.")
    boss = data.get("boss", False)
    if not isinstance(boss, bool):
        raise ValueError("adv: boss должен быть логическим значением.")
    return {"enemies": clean, "boss": boss}


def validate_amber(data: Any) -> dict[str, Any]:
    if not isinstance(data, dict):
        raise ValueError("amber: ответ должен быть объектом.")
    kind = data.get("type")
    progress = data.get("progress")
    if isinstance(kind, bool) or not isinstance(kind, int) or not 0 <= kind <= 2:
        raise ValueError("amber: type должен быть от 0 до 2.")
    if isinstance(progress, bool) or not isinstance(progress, (int, float)) or not math.isfinite(progress) or not 0 <= progress <= 100:
        raise ValueError("amber: progress должен быть от 0 до 100.")
    return {"type": kind, "progress": float(progress)}


def validate_legacy(data: Any) -> dict[str, Any]:
    if not isinstance(data, dict):
        raise ValueError("legacy: ответ должен быть объектом.")
    names = data.get("names")
    if not isinstance(names, list) or not names or len(names) > 100:
        raise ValueError("legacy: нужен список названий наследий.")
    clean = []
    for name in names:
        if not isinstance(name, str) or not name.strip() or len(name.strip()) > 120:
            raise ValueError("legacy: некорректное название наследия.")
        clean.append(name.strip())
    return {"names": clean}


def validate_sort(data: Any) -> dict[str, Any]:
    if not isinstance(data, dict) or not isinstance(data.get("flasks"), list):
        raise ValueError("sort: flasks должен быть массивом колб.")
    flasks = data["flasks"]
    cap = data.get("capacity", 4)
    if isinstance(cap, bool) or not isinstance(cap, int) or not 2 <= cap <= 8 or not 2 <= len(flasks) <= 30:
        raise ValueError("sort: неверное число колб или вместимость.")
    clean = []
    for flask in flasks:
        if not isinstance(flask, list) or len(flask) > cap or any(not isinstance(color, str) or color not in SORT_COLORS for color in flask):
            raise ValueError("sort: неверное содержимое колбы.")
        clean.append(list(flask))
    return {"flasks": clean, "capacity": cap}


def validate_hex(data: Any) -> dict[str, Any]:
    if not isinstance(data, dict):
        raise ValueError("hex: ответ должен быть объектом.")
    return data
