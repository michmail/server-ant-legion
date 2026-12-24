"""Regression tests using public Flower Board reference arrangements.

The fixtures are structured examples copied from a public helper page, not
screenshots from the game. They exercise the deterministic solver only.
"""
import json
from pathlib import Path

from app.solvers.flower import analyze_flower

FIXTURE_PATH = Path(__file__).parent / "fixtures" / "flower_public_reference.json"


def test_public_flower_reference_arrangements():
    fixture = json.loads(FIXTURE_PATH.read_text(encoding="utf-8"))
    assert fixture["source_type"] == "public_helper_reference_patterns_not_game_screenshots"

    for board_case in fixture["boards"]:
        assert len(board_case["cells"]) == 35, board_case["id"]
        result = analyze_flower(board_case["cells"])
        assert result["ok"] is True, board_case["id"]
        assert result["flowers_placed"] == 35, board_case["id"]
        assert set(board_case["expected_combination_ids"]).issubset(
            set(result["used_combinations"])
        ), board_case["id"]
