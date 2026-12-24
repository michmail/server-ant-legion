"""Troop training buff/time calculator matching buff-calculator/buff.js."""
from __future__ import annotations

from typing import Any

TIER_POWER = {1:4,2:6,3:8,4:12,5:15,6:20,7:25,8:33,9:45,10:60,11:80,12:100,13:125}
TIER_MM = {1:5,2:10,3:15,4:22,5:30,6:40,7:55,8:70,9:85,10:110,11:125,12:150,13:160}


def calculate_buff(data: dict[str, Any]) -> dict[str, Any]:
    tier = data.get("tier", 1)
    mode = data.get("mode", "time")
    build_time = float(data.get("buildTimeSec", 0))
    if build_time < 0:
        raise ValueError("Время подготовки не может быть отрицательным.")
    power_per_unit = TIER_POWER[tier]
    if mode == "time":
        hours = float(data.get("speedupHours", 0))
        if hours < 0:
            raise ValueError("Ускорение не может быть отрицательным.")
        units = int(hours * 3600 // build_time) if build_time > 0 else 0
    elif mode == "buff":
        power_target = float(data.get("powerBuff", 0))
        if power_target < 0:
            raise ValueError("Целевая мощь не может быть отрицательной.")
        units = int(-(-power_target // power_per_unit))
    else:
        raise ValueError("Режим должен быть time или buff.")

    resources = {}
    for key in ("food", "leaves", "water", "mushrooms"):
        unit_cost = float(data.get(key, 0))
        if unit_cost < 0:
            raise ValueError(f"{key}: значение не может быть отрицательным.")
        resources[key] = round(unit_cost * units)
    total_seconds = round(build_time * units)
    return {
        "ok": True, "mode": mode, "tier": tier, "troop": data.get("troop", "fighter"),
        "units": units, "power_per_unit": power_per_unit,
        "total_power": units * power_per_unit,
        "mm_per_unit": TIER_MM[tier],
        "efficiency": f"{TIER_MM[tier] / power_per_unit:.2f}",
        "total_seconds": total_seconds,
        "total_hours": total_seconds / 3600,
        "total_days": total_seconds / 86400,
        "resources": resources,
    }
