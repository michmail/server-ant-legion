from app.solvers.tetra import solve_tetra


def test_tetra_places_single_cell_and_returns_board():
    result = solve_tetra(["000000000"] * 9, [["1"] , ["1"], ["1"]])
    assert result["ok"] is True
    assert [p["status"] for p in result["placements"]] == ["placed"] * 3
    assert sum(row.count("1") for row in result["board"]) == 3


def test_tetra_clears_completed_row():
    board = ["111111110"] + ["000000000"] * 8
    result = solve_tetra(board, [["1"], ["0"], ["0"]])
    assert result["placements"][0]["lines_cleared"] == 1
    assert result["placements"][0]["score_gained"] == 9
    assert result["board"][0] == "000000000"


def test_tetra_reports_unplaceable_piece():
    board = ["111111111"] * 9
    result = solve_tetra(board, [["1"], ["0"], ["0"]])
    assert result["placements"][0]["status"] == "unavailable"
