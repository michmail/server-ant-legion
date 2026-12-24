from app.solvers.trap import solve_trap_avoid


def test_trap_avoid_prefers_safe_corner_on_empty_board():
    result = solve_trap_avoid(["....."] * 5)
    assert result["ok"] is True
    assert result["status"] == "found"
    assert result["cell"] == {"row": 0, "col": 0}
    assert result["candidates"] == 25


def test_trap_avoid_ignores_already_opened_cells():
    result = solve_trap_avoid(["1....", ".....", ".....", ".....", "....."])
    assert result["ok"] is True
    assert result["cell"] != {"row": 0, "col": 0}
    assert result["candidates"] == 24


def test_trap_avoid_returns_no_moves_when_full():
    result = solve_trap_avoid(["11111"] * 5)
    assert result == {"ok": False, "status": "no_moves", "cell": None}
