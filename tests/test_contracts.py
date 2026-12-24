import pytest

from app.recognition.pipeline import validate_recognized_payload


def test_tetra_contract():
    result = validate_recognized_payload("tetra", {
        "board": ["........."] * 9,
        "pieces": [["##"], ["#"], ["##", ".#"]],
    })
    assert len(result["board"]) == 9
    assert len(result["pieces"]) == 3


def test_tetra_rejects_wrong_board_size():
    with pytest.raises(ValueError):
        validate_recognized_payload("tetra", {"board": ["........."], "pieces": [["#"]] * 3})


def test_trap_contract():
    result = validate_recognized_payload("trap", {
        "opened": ["....."] * 5, "mode": "create", "scheme": 2,
    })
    assert result["mode"] == "create"


def test_flower_contract():
    result = validate_recognized_payload("flower", {
        "counts": {"white": 3, "blue": 2}, "unit": "scout",
        "board": ["white"] * 35,
    })
    assert len(result["board"]) == 35


def test_calc_contract():
    result = validate_recognized_payload("calc", {
        "troop": "fighter", "mode": "time", "tier": 4, "food": 120,
    })
    assert result["food"] == 120


def test_sort_contract():
    result = validate_recognized_payload("sort", {
        "flasks": [["a", "b"], [], ["b", "a"]], "capacity": 4,
    })
    assert len(result["flasks"]) == 3


def test_rejects_unknown_task():
    with pytest.raises(ValueError):
        validate_recognized_payload("unknown-game", {})
