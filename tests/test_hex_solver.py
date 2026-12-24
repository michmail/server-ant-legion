from app.solvers.hex import solve_hex


def board(radius=2):
    cells = []
    for q in range(-radius, radius + 1):
        for r in range(max(-radius, -q-radius), min(radius, -q+radius) + 1):
            d = max(abs(q), abs(r), abs(-q-r))
            st = "open"
            if d == radius and radius >= 2:
                st = "locked" if q == 0 or r == 0 or q+r == 0 else "hidden"
            cells.append({"q":q,"r":r,"st":st,"stack":[]})
    return cells


def test_hex_returns_legal_hint_on_empty_radius_two_board():
    result = solve_hex({"radius":2,"cells":board(),"tray":[[0,0],[1,1],[2,2]]})
    assert result["ok"] is True
    move = result["move"]
    cell = board()[move["cell"]]
    assert cell["st"] == "open"
    assert move["group"] in (0,1,2)


def test_hex_reports_no_moves_when_all_open_cells_are_filled():
    cells = board()
    for cell in cells:
        if cell["st"] == "open":
            cell["stack"] = [0]
    result = solve_hex({"radius":2,"cells":cells,"tray":[[0],[1],[2]]})
    assert result == {"ok":False,"status":"no_moves","move":None}
