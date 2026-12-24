from app.solvers.sort import solve_sort


def replay(flasks, moves, capacity):
    state = [list(flask) for flask in flasks]
    for source, target, amount in moves:
        assert 0 <= source < len(state)
        assert 0 <= target < len(state)
        assert source != target
        assert amount > 0
        color = state[source][-1]
        assert all(cell == color for cell in state[source][-amount:])
        assert not state[target] or state[target][-1] == color
        assert len(state[target]) + amount <= capacity
        del state[source][-amount:]
        state[target].extend([color] * amount)
    return state


def test_sort_solver_returns_verified_plan():
    flasks = [["a", "a", "b", "b"], ["b", "b", "a", "a"], [], []]
    result = solve_sort(flasks, capacity=4)
    assert result["ok"] is True
    assert result["status"] == "found"
    assert result["moves"]
    assert result["nodes"] > 0
    final_state = replay(flasks, result["moves"], 4)
    assert all(not flask or len(set(flask)) == 1 for flask in final_state)


def test_sort_solver_accepts_already_solved_state():
    result = solve_sort([["a", "a"], ["b", "b"], []], capacity=2)
    assert result == {"ok": True, "status": "found", "moves": [], "nodes": 0}


def test_sort_solver_rejects_unknown_colors():
    try:
        solve_sort([["?", "a"], ["a", "?"]], capacity=2)
    except ValueError as exc:
        assert "Неизвестный цвет" in str(exc)
    else:
        raise AssertionError("Expected ValueError")


def test_sort_solver_keeps_original_flask_indices_with_symmetric_empty_flasks():
    flasks = [["a", "b"], ["b", "a"], [], [], []]
    result = solve_sort(flasks, capacity=2)
    assert result["ok"] is True
    final_state = replay(flasks, result["moves"], 2)
    assert all(not flask or len(set(flask)) == 1 for flask in final_state)
    assert sum(bool(flask) for flask in final_state) == 2


def test_sort_solver_supports_reveal_mode_for_unknown_top():
    flasks = [["?", "a"], ["b", "b"], ["a", "b"], []]
    result = solve_sort(flasks, capacity=2)
    assert result["ok"] is True
    assert result["status"] == "found"
    assert result["reveal"] is True
    final_state = replay(flasks, result["moves"], 2)
    assert any(flask and flask[-1] == "?" for flask in final_state)


def test_sort_solver_returns_immediately_when_unknown_is_already_on_top():
    result = solve_sort([["a", "?"], ["b", "b"], []], capacity=2)
    assert result["ok"] is True
    assert result["moves"] == []
    assert result["reveal"] is True
