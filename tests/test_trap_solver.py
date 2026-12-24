from app.solvers.trap import solve_trap_avoid, solve_trap_create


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


def test_trap_create_mode_uses_scheme_key_cells():
    result = solve_trap_create(['.....'] * 5, 1)
    assert result['ok'] is True
    assert result['status'] == 'found'
    assert result['scheme'] == 1
    assert result['candidates'] == 25


def test_trap_create_mode_rejects_unknown_scheme():
    try:
        solve_trap_create(['.....'] * 5, 99)
    except ValueError:
        pass
    else:
        raise AssertionError('Expected ValueError')

def test_trap_create_mode_completes_existing_four_cell_line_first():
    result = solve_trap_create(['1111.', '.....', '.....', '.....', '.....'], 1)
    assert result['cell'] == {'row': 0, 'col': 4}