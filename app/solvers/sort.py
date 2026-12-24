"""Deterministic solver for the flask-sorting game.

Flasks are lists ordered bottom-to-top. A move pours the top contiguous
run of one color into an empty flask or onto the same color.
"""
from __future__ import annotations

from collections import deque
from typing import Any


def _top_run(flask: tuple[str, ...]) -> tuple[str, int]:
    if not flask:
        return "", 0
    color = flask[-1]
    n = 1
    for value in reversed(flask[:-1]):
        if value != color:
            break
        n += 1
    return color, n


def _has_reveal(state: tuple[tuple[str, ...], ...]) -> bool:
    return any(flask and flask[-1] == "?" for flask in state)


def _is_solved(state: tuple[tuple[str, ...], ...]) -> bool:
    seen: set[str] = set()
    for flask in state:
        if not flask:
            continue
        if len(set(flask)) != 1 or flask[0] in seen or "?" in flask:
            return False
        seen.add(flask[0])
    return True


def solve_sort(
    flasks: list[list[str]], capacity: int = 4, max_nodes: int = 150_000
) -> dict[str, Any]:
    """Return a verified move plan. Move format is [from_index, to_index, count]."""
    if not isinstance(capacity, int) or isinstance(capacity, bool) or not 2 <= capacity <= 8:
        raise ValueError("Вместимость колбы должна быть от 2 до 8.")
    if not isinstance(flasks, list) or not 2 <= len(flasks) <= 30:
        raise ValueError("Нужно от 2 до 30 колб.")
    start = tuple(tuple(x) for x in flasks)
    if any(len(f) > capacity for f in start):
        raise ValueError("Колба превышает вместимость.")
    if any(not isinstance(c, str) or c not in "abcdefghijklmn?" for f in start for c in f):
        raise ValueError("Неизвестный цвет: допускаются a–n и ?.")
    reveal = any("?" in flask for flask in start)
    counts: dict[str, int] = {}
    for flask in start:
        for color in flask:
            if color != "?":
                counts[color] = counts.get(color, 0) + 1
    if not reveal and any(n != capacity for n in counts.values()):
        raise ValueError("Для каждого цвета должно быть ровно столько клеток, сколько вмещает одна колба.")
    if (_has_reveal(start) if reveal else _is_solved(start)):
        result = {"ok": True, "status": "found", "moves": [], "nodes": 0}
        if reveal:
            result["reveal"] = True
        return result

    # Keep indexed states intact: moves refer to the browser's original flask
    # positions, so sorting/canonicalizing flasks would corrupt move indices.
    queue = deque([start])
    parent: dict[
        tuple[tuple[str, ...], ...],
        tuple[tuple[tuple[str, ...], ...], list[int]] | None,
    ] = {start: None}
    goal_state = None
    expanded = 0

    while queue:
        state = queue.popleft()
        expanded += 1
        if expanded > max_nodes:
            return {"ok": False, "status": "limit", "moves": [], "nodes": expanded}
        if (_has_reveal(state) if reveal else _is_solved(state)):
            goal_state = state
            break

        seen_empty = False
        for i, source in enumerate(state):
            if not source:
                continue
            color, run = _top_run(source)
            if color == "?":
                continue
            for j, target in enumerate(state):
                if i == j or len(target) >= capacity:
                    continue
                if target:
                    if target[-1] != color:
                        continue
                else:
                    # Empty flasks are interchangeable for search expansion;
                    # use the first available one to avoid duplicate branches.
                    if seen_empty:
                        continue
                    seen_empty = True
                    if run == len(source):
                        continue
                amount = min(run, capacity - len(target))
                next_state = list(state)
                next_state[i] = source[:-amount]
                next_state[j] = target + (color,) * amount
                next_tuple = tuple(next_state)
                if next_tuple in parent:
                    continue
                parent[next_tuple] = (state, [i, j, amount])
                queue.append(next_tuple)

    if goal_state is None:
        return {"ok": False, "status": "fail", "moves": [], "nodes": expanded}

    moves: list[list[int]] = []
    cursor = goal_state
    while parent[cursor] is not None:
        previous, move = parent[cursor]  # type: ignore[misc]
        moves.append(move)
        cursor = previous
    moves.reverse()

    replay = [list(f) for f in start]
    for source, target, amount in moves:
        if not (0 <= source < len(replay) and 0 <= target < len(replay)):
            raise RuntimeError("Внутренняя ошибка проверки плана.")
        if source == target or amount < 1 or len(replay[target]) + amount > capacity:
            raise RuntimeError("Внутренняя ошибка проверки плана.")
        color, run = _top_run(tuple(replay[source]))
        if not color or amount > run or (replay[target] and replay[target][-1] != color):
            raise RuntimeError("Внутренняя ошибка проверки плана.")
        del replay[source][-amount:]
        replay[target].extend([color] * amount)
    final_state = tuple(tuple(f) for f in replay)
    if not (_has_reveal(final_state) if reveal else _is_solved(final_state)):
        raise RuntimeError("План не прошёл финальную проверку.")
    result = {"ok": True, "status": "found", "moves": moves, "nodes": expanded}
    if reveal:
        result["reveal"] = True
    return result
