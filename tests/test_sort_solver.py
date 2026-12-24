from app.solvers.sort import solve_sort


def test_sort_solver_returns_verified_plan():
    result = solve_sort(
        [["a", "a", "b", "b"], ["b", "b", "a", "a"], [], []],
        capacity=4,
    )
    assert result["ok"] is True
    assert result["status"] == "found"
    assert result["moves"]
    assert result["nodes"] > 0


def test_sort_solver_accepts_already_solved_state():
    result = solve_sort([["a", "a"], ["b", "b"], []], capacity=2)
    assert result == {"ok": True, "status": "found", "moves": [], "nodes": 0}


def test_sort_solver_rejects_unknown_colors():
    try:
        solve_sort([["?", "a"], ["a", "?"]], capacity=2)
    except ValueError as exc:
        assert "неизвестные цвета" in str(exc)
    else:
        raise AssertionError("Expected ValueError")
