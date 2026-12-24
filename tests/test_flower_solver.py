from app.solvers.flower import analyze_flower


def test_flower_finds_horizontal_three_color_combo():
    board = [None] * 35
    board[0:3] = ["red", "yellow", "purple"]
    result = analyze_flower(board)
    assert result["status"] == "found"
    assert result["used_combinations"] == [1]
    assert result["total_power"] == 2000
    assert result["active_bonuses"] == [{"unit": "shooter", "type": "health", "value": 10}]


def test_flower_finds_rare_four_same_colors():
    board = [None] * 35
    board[7:11] = ["blue"] * 4
    result = analyze_flower(board)
    assert result["used_combinations"] == [13]
    assert result["total_power"] == 5000
    assert result["active_bonuses"][0]["value"] == 20


def test_flower_deduplicates_same_combo_id_and_bonus():
    board = [None] * 35
    board[0:3] = ["red", "yellow", "purple"]
    board[7:10] = ["red", "yellow", "purple"]
    result = analyze_flower(board)
    assert result["used_combinations"] == [1]
    assert len(result["active_bonuses"]) == 1


def test_flower_empty_board_has_no_combinations():
    result = analyze_flower([None] * 35)
    assert result["status"] == "none"
    assert result["total_power"] == 0
