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



def test_adv_contract():
    result = validate_recognized_payload("adv", {
        "enemies": ["fighter", "shooter", "scout", "", "fighter", "", "scout", "", "shooter"],
        "boss": True,
    })
    assert len(result["enemies"]) == 9
    assert result["boss"] is True


def test_amber_contract():
    result = validate_recognized_payload("amber", {"type": 2, "progress": 55})
    assert result == {"type": 2, "progress": 55.0}


def test_legacy_contract():
    result = validate_recognized_payload("legacy", {"names": ["Наследие A", "Наследие B"]})
    assert result["names"] == ["Наследие A", "Наследие B"]


def test_new_task_contracts_reject_invalid_data():
    with pytest.raises(ValueError):
        validate_recognized_payload("adv", {"enemies": ["fighter"]})
    with pytest.raises(ValueError):
        validate_recognized_payload("amber", {"type": 4, "progress": 101})
    with pytest.raises(ValueError):
        validate_recognized_payload("legacy", {"names": [""]})


def test_rejects_unknown_task():
    with pytest.raises(ValueError):
        validate_recognized_payload("unknown-game", {})
