"""Greedy 9x9 placement solver matching the browser's Tetra heuristic."""
from __future__ import annotations

from typing import Any

SIZE = 9


def _normalize(cells: list[tuple[int, int]]) -> list[tuple[int, int]]:
    min_r = min(r for r, _ in cells)
    min_c = min(c for _, c in cells)
    return sorted((r - min_r, c - min_c) for r, c in cells)


def _variants(cells: list[tuple[int, int]]) -> list[list[tuple[int, int]]]:
    result = []
    seen = set()
    current = _normalize(cells)
    for _ in range(4):
        key = tuple(current)
        if key not in seen:
            seen.add(key)
            result.append(current)
        current = _normalize([(c, -r) for r, c in current])
    return result


def _clear_lines(board: list[list[int]]) -> tuple[int, int]:
    rows = [r for r in range(SIZE) if all(board[r][c] for c in range(SIZE))]
    cols = [c for c in range(SIZE) if all(board[r][c] for r in range(SIZE))]
    cleared = {(r, c) for r in rows for c in range(SIZE)}
    cleared.update((r, c) for c in cols for r in range(SIZE))
    for r, c in cleared:
        board[r][c] = 0
    return len(rows) + len(cols), len(cleared)


def _heuristic(board: list[list[int]]) -> int:
    score = 0
    for row in board:
        n = sum(row)
        score += 100 if n == SIZE else 8 if n == SIZE - 1 else 2 if n == SIZE - 2 else 0
    for c in range(SIZE):
        n = sum(board[r][c] for r in range(SIZE))
        score += 100 if n == SIZE else 8 if n == SIZE - 1 else 2 if n == SIZE - 2 else 0
    return score


def solve_tetra(board: list[str], pieces: list[list[str]]) -> dict[str, Any]:
    if not isinstance(board, list) or len(board) != SIZE or any(
        not isinstance(row, str) or len(row) != SIZE or any(ch not in "1#Xx0." for ch in row)
        for row in board
    ):
        raise ValueError("Поле Tetra должно быть матрицей 9×9.")
    if not isinstance(pieces, list) or len(pieces) != 3:
        raise ValueError("Нужно передать ровно три фигуры.")
    state = [[int(ch in "1#Xx") for ch in row] for row in board]
    placements = []

    for piece_index, piece in enumerate(pieces):
        if not isinstance(piece, list) or not piece or len(piece) > 5:
            raise ValueError("Некорректная фигура.")
        cells = []
        width = len(piece[0]) if isinstance(piece[0], str) else 0
        if not 1 <= width <= 5 or any(not isinstance(row, str) or len(row) != width for row in piece):
            raise ValueError("Некорректная матрица фигуры.")
        for r, row in enumerate(piece):
            for c, ch in enumerate(row):
                if ch in "#1Xx":
                    cells.append((r, c))
                elif ch not in "0.":
                    raise ValueError("Неизвестный символ фигуры.")
        if not cells:
            placements.append({"piece": piece_index, "status": "empty"})
            continue

        best = None
        for variant in _variants(cells):
            height = max(r for r, _ in variant) + 1
            width = max(c for _, c in variant) + 1
            for r0 in range(SIZE - height + 1):
                for c0 in range(SIZE - width + 1):
                    if any(state[r0 + r][c0 + c] for r, c in variant):
                        continue
                    for r, c in variant:
                        state[r0 + r][c0 + c] = 1
                    full_lines = sum(all(state[r][c] for c in range(SIZE)) for r in range(SIZE))
                    full_lines += sum(all(state[r][c] for r in range(SIZE)) for c in range(SIZE))
                    value = full_lines * 1000 + _heuristic(state)
                    for r, c in variant:
                        state[r0 + r][c0 + c] = 0
                    if best is None or value > best["value"]:
                        best = {"value": value, "row": r0, "col": c0, "cells": variant}

        if best is None:
            placements.append({"piece": piece_index, "status": "unavailable"})
            continue
        for r, c in best["cells"]:
            state[best["row"] + r][best["col"] + c] = 1
        lines_cleared, cells_cleared = _clear_lines(state)
        placements.append({
            "piece": piece_index, "status": "placed",
            "row": best["row"], "col": best["col"],
            "cells": [[r, c] for r, c in best["cells"]],
            "lines_cleared": lines_cleared,
            "score_gained": lines_cleared * 9,
            "cells_cleared": cells_cleared,
        })

    return {
        "ok": True, "status": "found", "placements": placements,
        "board": ["".join("1" if cell else "0" for cell in row) for row in state],
    }
