"""Flower-board combination analyzer matching the browser's 5x7 rules."""
from __future__ import annotations

from typing import Any

COLORS = {"white", "blue", "purple", "yellow", "red"}
COMBINATIONS = [
    (1,"horizontal",("red","yellow","purple"),"shooter","health",7,"common","Г - К Ж Ф","Здоровье солдата-стрелка +10%",2000),
    (2,"horizontal",("white","yellow","purple"),"fighter","health",4,"common","Г - Б Ж Ф","Здоровье солдата-бойца +10%",2000),
    (3,"horizontal",("blue","yellow","purple"),"scout","health",1,"common","Г - С Ж Ф","Здоровье солдата-разведчика +10%",2000),
    (4,"horizontal",("red","white","blue"),"army","defense",10,"common","Г - К Б С","Защита армии +5%",2000),
    (5,"horizontal",("blue","white","red"),"army","health",11,"common","Г - С Б К","Здоровье армии +5%",2000),
    (6,"vertical",("red","yellow","purple"),"shooter","defense",8,"common","В - К Ж Ф","Защита солдата-стрелка +10%",2000),
    (7,"vertical",("white","yellow","purple"),"fighter","defense",5,"common","В - Б Ж Ф","Защита солдата-бойца +10%",2000),
    (8,"vertical",("blue","yellow","purple"),"scout","defense",2,"common","В - С Ж Ф","Защита солдата-разведчика +10%",2000),
    (9,"vertical",("red","white","blue"),"army","defense",10,"common","В - К Б С","Защита армии +5%",2000),
    (10,"vertical",("blue","white","red"),"army","health",11,"common","В - С Б К","Здоровье армии +5%",2000),
    (11,"horizontal",("red",)*4,"shooter","attack",9,"rare","Г - К К К К","Атака солдата-стрелка +20%",5000),
    (12,"horizontal",("white",)*4,"fighter","attack",6,"rare","Г - Б Б Б Б","Атака солдата-бойца +20%",5000),
    (13,"horizontal",("blue",)*4,"scout","attack",3,"rare","Г - С С С С","Атака солдата-разведчика +20%",5000),
    (14,"horizontal",("purple",)*4,"army","defense",12,"rare","Г - Ф Ф Ф Ф","Защита армии +20%",5000),
    (15,"horizontal",("yellow",)*4,"army","health",13,"rare","Г - Ж Ж Ж Ж","Здоровье армии +20%",5000),
    (16,"vertical",("red",)*4,"shooter","attack",9,"rare","В - К К К К","Атака солдата-стрелка +20%",5000),
    (17,"vertical",("white",)*4,"fighter","attack",6,"rare","В - Б Б Б Б","Атака солдата-бойца +20%",5000),
    (18,"vertical",("blue",)*4,"scout","attack",3,"rare","В - С С С С","Атака солдата-разведчика +20%",5000),
    (19,"vertical",("purple",)*4,"army","defense",12,"rare","В - Ф Ф Ф Ф","Защита армии +20%",5000),
    (20,"vertical",("yellow",)*4,"army","health",13,"rare","В - Ж Ж Ж Ж","Здоровье армии +20%",5000),
]


def analyze_flower(board: list[str | None]) -> dict[str, Any]:
    if not isinstance(board, list) or len(board) != 35:
        raise ValueError("Поле цветков должно содержать 35 клеток.")
    if any(cell not in COLORS and cell is not None for cell in board):
        raise ValueError("Неизвестный цвет на поле цветков.")

    found: dict[int, dict[str, Any]] = {}
    for orientation in ("horizontal", "vertical"):
        for start in range(35):
            row, col = divmod(start, 7)
            for length in (4, 3):
                if orientation == "horizontal":
                    if col + length > 7:
                        continue
                    indices = [row * 7 + col + offset for offset in range(length)]
                else:
                    if row + length > 5:
                        continue
                    indices = [(row + offset) * 7 + col for offset in range(length)]
                colors = tuple(board[index] for index in indices)
                if any(color is None for color in colors):
                    continue
                for item in COMBINATIONS:
                    cid, direction, pattern, unit, bonus_type, bonus_id, rarity, name, description, power = item
                    if direction == orientation and pattern == colors and cid not in found:
                        found[cid] = {
                            "id": cid, "type": direction, "unit": unit,
                            "bonus_type": bonus_type, "bonus_id": bonus_id,
                            "rarity": rarity, "name": name, "description": description,
                            "power": power, "cells": indices,
                        }
                        break

    active = []
    covered = set()
    for combo in found.values():
        key = (combo["unit"], combo["bonus_type"])
        if key in covered:
            continue
        covered.add(key)
        active.append({
            "unit": combo["unit"], "type": combo["bonus_type"],
            "value": 20 if combo["rarity"] == "rare" else (5 if combo["unit"] == "army" else 10),
        })
    combos = list(found.values())
    return {
        "ok": True, "status": "found" if combos else "none",
        "used_combinations": [combo["id"] for combo in combos],
        "combinations": combos, "active_bonuses": active,
        "total_power": sum(combo["power"] for combo in combos),
        "flowers_placed": sum(cell is not None for cell in board),
    }
