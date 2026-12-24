"""Deterministic hint scoring for the 5x5 trap game (avoid mode)."""
from __future__ import annotations

from typing import Any

SIZE = 5


def _lines() -> list[tuple[str, int, list[tuple[int, int]]]]:
    result = []
    for row in range(SIZE):
        result.append(("horizontal", row, [(row, col) for col in range(SIZE)]))
    for col in range(SIZE):
        result.append(("vertical", col, [(row, col) for row in range(SIZE)]))
    result.append(("diagonal", 1, [(i, i) for i in range(SIZE)]))
    result.append(("diagonal", 2, [(i, SIZE - 1 - i) for i in range(SIZE)]))
    return result


def solve_trap_avoid(opened: list[str]) -> dict[str, Any]:
    """Choose the lowest-risk cell using the same heuristic as the browser client."""
    if not isinstance(opened, list) or len(opened) != SIZE:
        raise ValueError("Поле должно содержать 5 строк.")
    board = []
    for row in opened:
        if not isinstance(row, str) or len(row) != SIZE or any(ch not in "1#Xx0." for ch in row):
            raise ValueError("Некорректная строка поля 5×5.")
        board.append([ch in "1#Xx" for ch in row])

    completed = {
        (kind, index)
        for kind, index, cells in _lines()
        if all(board[r][c] for r, c in cells)
    }
    candidates = []
    for row in range(SIZE):
        for col in range(SIZE):
            if board[row][col]:
                continue
            score = 0
            for kind, index, cells in _lines():
                if (row, col) not in cells:
                    continue
                opened_count = sum(board[r][c] for r, c in cells)
                if opened_count >= 2:
                    score += opened_count * 10
                if opened_count >= 4:
                    score += 100
                if (kind, index) in completed:
                    score += 1000
            distance = abs(row - 2) + abs(col - 2)
            score -= distance * 2
            is_corner = row in (0, 4) and col in (0, 4)
            is_edge = (row in (0, 4) or col in (0, 4)) and not is_corner
            if is_corner:
                score -= 15
            elif is_edge:
                score -= 5
            candidates.append({"row": row, "col": col, "score": score})

    if not candidates:
        return {"ok": False, "status": "no_moves", "cell": None}
    best = min(candidates, key=lambda item: item["score"])
    return {"ok": True, "status": "found", "cell": {"row": best["row"], "col": best["col"]},
            "score": best["score"], "candidates": len(candidates)}
