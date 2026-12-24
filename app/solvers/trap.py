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


SCHEMES = {
    1: ([('horizontal',0),('horizontal',4),('vertical',0),('vertical',4),('diagonal',1)], [(0,0),(0,4),(4,0),(4,4),(2,2)]),
    2: ([('horizontal',2),('vertical',2),('diagonal',1),('diagonal',2),('horizontal',1)], [(2,2),(0,0),(4,4),(0,4),(4,0)]),
    3: ([('diagonal',1),('diagonal',2),('horizontal',0),('horizontal',4),('vertical',2)], [(2,2),(0,0),(4,4),(0,4),(4,0)]),
    4: ([('horizontal',2),('vertical',2),('diagonal',1),('diagonal',2),('horizontal',1)], [(2,2),(1,1),(3,3),(1,3),(3,1)]),
    5: ([('horizontal',0),('horizontal',4),('vertical',0),('vertical',4),('diagonal',1)], [(0,0),(0,4),(4,0),(4,4),(2,2)]),
    6: ([('horizontal',0),('horizontal',2),('horizontal',4),('diagonal',1),('diagonal',2)], [(0,0),(0,4),(4,0),(4,4),(2,2)]),
    7: ([('horizontal',0),('horizontal',2),('horizontal',4),('vertical',1),('vertical',3)], [(0,1),(0,3),(4,1),(4,3),(2,2)]),
    8: ([('horizontal',0),('horizontal',4),('vertical',0),('vertical',4),('horizontal',2)], [(0,0),(0,4),(4,0),(4,4),(2,2)]),
}

def solve_trap_create(opened: list[str], scheme_id: int, types: list[str] | None = None) -> dict[str, Any]:
    if scheme_id not in SCHEMES:
        raise ValueError('Неизвестная схема создания линий.')
    if not isinstance(opened, list) or len(opened) != 5 or any(not isinstance(row, str) or len(row) != 5 or any(ch not in '1#Xx0.' for ch in row) for row in opened):
        raise ValueError('Поле должно быть матрицей 5×5.')
    board = [[ch in '1#Xx' for ch in row] for row in opened]
    if types is not None and (len(types) != 5 or any(len(row) != 5 or any(ch not in 'ate' for ch in row) for row in types)):
        raise ValueError('Некорректные типы клеток.')
    lines = _lines()
    completed = {(kind, idx) for kind, idx, cells in lines if all(board[r][c] for r,c in cells)}
    moves = sum(sum(row) for row in board)
    if moves >= 16:
        return {'ok': False, 'status': 'no_moves', 'cell': None}
    scheme_lines, key_cells = SCHEMES[scheme_id]
    urgency = max(1, (5 - len(completed)) / max(16 - moves, 1)) * 10
    candidates = []
    for row in range(5):
        for col in range(5):
            if board[row][col]:
                continue
            score = 10000000 if any((row,col) in cells and sum(board[r][c] for r,c in cells) == 4 for _,_,cells in lines) else 0.0
            for kind, idx, cells in lines:
                if (row,col) not in cells or (kind,idx) in completed:
                    continue
                count = sum(board[r][c] for r,c in cells)
                if count == 4: score += 500000 * urgency
                elif count == 3: score += 50000 * urgency
                elif count == 2: score += 5000 * urgency
                elif count == 1: score += 500
            if (row,col) in key_cells:
                score += 5000 * urgency
            for kind, idx in scheme_lines:
                cells = next((line for k,i,line in lines if k == kind and i == idx), None)
                if cells is None or (row,col) not in cells or (kind,idx) in completed:
                    continue
                count = sum(board[r][c] for r,c in cells)
                if count == 4: score += 100000 * urgency
                elif count == 3: score += 10000 * urgency
                elif count == 2: score += 1000 * urgency
                elif count == 1: score += 100 * urgency
                else: score += 10
            early = moves < 5
            if (row,col) == (2,2): score += 50000 if early else 1000
            elif (row == 2 and col in (1,3)) or (col == 2 and row in (1,3)): score += 20000 if early else 500
            elif row in (0,4) and col in (0,4): score += 15000 if early else 400
            elif row in (0,4) or col in (0,4): score += 10000 if early else 300
            else: score += 5000 if early else 100
            if types is not None:
                if types[row][col] == 'a': score += 10000 if early else 200
                elif types[row][col] == 't': score += 5000 if early else 50
            candidates.append({'row':row,'col':col,'score':score})
    if not candidates:
        return {'ok': False, 'status': 'no_moves', 'cell': None}
    best = max(candidates, key=lambda item: item['score'])
    return {'ok': True, 'status': 'found', 'cell': {'row':best['row'],'col':best['col']}, 'score':round(best['score'],3), 'candidates':len(candidates), 'scheme':scheme_id}