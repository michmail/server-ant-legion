"""Hex tile merge game hint solver, ported from the browser's HexCore rules."""
from __future__ import annotations

from copy import deepcopy
from typing import Any

DIRS = ((1,0),(1,-1),(0,-1),(-1,0),(-1,1),(0,1))
MAX_HEIGHT = 30


def _top(stack: list[int]) -> tuple[int, int]:
    if not stack:
        return -1, 0
    color = stack[-1]
    n = 1
    while n < len(stack) and stack[-1-n] == color:
        n += 1
    return color, n


def _neighbors(cells: list[dict[str, Any]]) -> list[list[int]]:
    by_coord = {(cell["q"], cell["r"]): i for i, cell in enumerate(cells)}
    return [[by_coord[(c["q"]+dq, c["r"]+dr)] for dq,dr in DIRS
             if (c["q"]+dq, c["r"]+dr) in by_coord] for c in cells]


def _free(cells: list[dict[str, Any]]) -> list[int]:
    return [i for i,c in enumerate(cells) if c["st"] == "open" and not c["stack"]]


def _resolve(cells: list[dict[str, Any]], neighbors: list[list[int]], burn: int) -> dict[str, int]:
    points = 0
    moves = burns = 0
    guard = 0
    changed = True
    while changed and guard < 2000:
        guard += 1
        changed = False
        for i, a in enumerate(cells):
            if not a["stack"]:
                continue
            ca, na = _top(a["stack"])
            for j in neighbors[i]:
                b = cells[j]
                if not b["stack"]:
                    continue
                cb, nb = _top(b["stack"])
                if ca != cb:
                    continue
                src, dst = i, j
                if na > nb or (na == nb and (len(a["stack"]) > len(b["stack"]) or
                                              (len(a["stack"]) == len(b["stack"]) and i > j))):
                    src, dst = j, i
                run_color, run_len = _top(cells[src]["stack"])
                if len(cells[dst]["stack"]) + run_len > MAX_HEIGHT:
                    continue
                del cells[src]["stack"][-run_len:]
                cells[dst]["stack"].extend([run_color] * run_len)
                moves += 1
                top_color, top_len = _top(cells[dst]["stack"])
                if top_len >= burn:
                    del cells[dst]["stack"][-top_len:]
                    points += top_len
                    burns += 1
                    for neighbor in neighbors[dst]:
                        if cells[neighbor]["st"] == "hidden":
                            cells[neighbor]["st"] = "open"
                changed = True
                break
            if changed:
                break
    return {"points": points, "moves": moves, "burns": burns}


def _evaluate(cells: list[dict[str, Any]], points: int) -> float:
    free = hsum = hmax = 0
    adj = 0.0
    for cell in cells:
        if cell["st"] != "open":
            continue
        stack = cell["stack"]
        if stack:
            hsum += len(stack)
            hmax = max(hmax, len(stack))
            run, n = _top(stack)
            adj += n*n*0.15
        else:
            free += 1
    return points*100 + free*12 - hsum*0.8 - hmax*1.5 + adj


def solve_hex(payload: dict[str, Any]) -> dict[str, Any]:
    radius = payload.get("radius", 3)
    raw_cells = payload.get("cells")
    tray = payload.get("tray")
    burn = payload.get("burn", 10)
    if isinstance(radius, bool) or not isinstance(radius, int) or not 1 <= radius <= 5:
        raise ValueError("Радиус поля должен быть от 1 до 5.")
    if not isinstance(raw_cells, list) or not isinstance(tray, list) or len(tray) != 3:
        raise ValueError("Нужны клетки поля и три группы в лотке.")
    expected = 1 + 3*radius*(radius+1)
    if len(raw_cells) != expected:
        raise ValueError(f"Для радиуса {radius} ожидается {expected} клеток.")
    cells = []
    coords = set()
    for item in raw_cells:
        if not isinstance(item, dict):
            raise ValueError("Клетка поля должна быть объектом.")
        q, r = item.get("q"), item.get("r")
        st, stack = item.get("st", "open"), item.get("stack", [])
        if (isinstance(q,bool) or not isinstance(q,int) or isinstance(r,bool) or not isinstance(r,int)
            or max(abs(q),abs(r),abs(-q-r)) > radius or (q,r) in coords):
            raise ValueError("Некорректные координаты клетки.")
        if st not in {"open","hidden","locked"} or not isinstance(stack,list) or len(stack)>MAX_HEIGHT:
            raise ValueError("Некорректное состояние клетки.")
        if any(isinstance(c,bool) or not isinstance(c,int) or not 0 <= c <= 5 for c in stack):
            raise ValueError("Цвет плитки должен быть числом от 0 до 5.")
        if st != "open" and stack:
            raise ValueError("Закрытая клетка не может содержать плитки.")
        coords.add((q,r))
        cells.append({"q":q,"r":r,"st":st,"stack":list(stack)})
    if len(coords) != expected:
        raise ValueError("Поле должно содержать все координаты гексагона.")
    if isinstance(burn,bool) or not isinstance(burn,int) or not 2 <= burn <= MAX_HEIGHT:
        raise ValueError("Порог сгорания должен быть от 2 до 30.")
    clean_tray = []
    for group in tray:
        if group is None:
            clean_tray.append(None)
        elif isinstance(group,list) and 1 <= len(group) <= 8 and all(
            isinstance(c,int) and not isinstance(c,bool) and 0 <= c <= 5 for c in group
        ):
            clean_tray.append(list(group))
        else:
            raise ValueError("Каждая группа должна содержать от 1 до 8 плиток цветов 0–5.")
    neighbors = _neighbors(cells)
    best = None
    for group_index, group in enumerate(clean_tray):
        if group is None:
            continue
        for cell_index in _free(cells):
            trial = deepcopy(cells)
            trial[cell_index]["stack"] = group[:]
            resolved = _resolve(trial, neighbors, burn)
            score = _evaluate(trial, resolved["points"]) + resolved["moves"]*2
            free_after = len(_free(trial))
            if free_after == 0:
                score -= 500
            if best is None or score > best["score"]:
                best = {"group":group_index,"cell":cell_index,"score":score,
                        "points":resolved["points"],"moves":resolved["moves"],
                        "burns":resolved["burns"],"free_after":free_after}
    if best is None:
        return {"ok":False,"status":"no_moves","move":None}
    cell = cells[best["cell"]]
    return {"ok":True,"status":"found","move":{
        "group":best["group"],"cell":best["cell"],"q":cell["q"],"r":cell["r"],
        "score":round(best["score"],3),"points":best["points"],
        "merges":best["moves"],"burns":best["burns"],"free_after":best["free_after"]
    }}
