import base64
from io import BytesIO

from fastapi.testclient import TestClient
from PIL import Image

from app.main import app

client = TestClient(app)


def png_base64() -> str:
    image = Image.new("RGB", (16, 16), "white")
    buf = BytesIO()
    image.save(buf, format="PNG")
    return base64.b64encode(buf.getvalue()).decode("ascii")


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_api_accepts_client_contract_and_fails_closed():
    response = client.post("/", json={
        "v": 1, "task": "tetra", "fmt": "data", "goal": "auto",
        "step": 1, "recent": [], "image": png_base64()
    })
    assert response.status_code == 200
    assert response.json()["kind"] == "done"
    assert "не откалибровано" in response.json()["message"]


def test_rejects_bad_base64():
    response = client.post("/", json={"v": 1, "task": "tetra", "image": "not base64!"})
    assert response.status_code == 400


def test_rejects_unknown_version():
    response = client.post("/", json={"v": 2, "task": "tetra", "image": png_base64()})
    assert response.status_code == 400


def test_capabilities_lists_supported_contracts():
    response = client.get("/capabilities")
    assert response.status_code == 200
    body = response.json()
    assert {"tetra", "trap", "calc", "flower", "sort", "hex", "adv", "amber", "legacy"} <= set(body["tasks"])
    assert body["recognition_calibrated"] is False


def test_sort_solver_endpoint():
    response = client.post("/solve/sort", json={
        "flasks": [["a", "a", "b", "b"], ["b", "b", "a", "a"], [], []],
        "capacity": 4,
    })
    assert response.status_code == 200
    body = response.json()
    assert body["ok"] is True
    assert body["status"] == "found"
    assert body["moves"]


def test_sort_solver_endpoint_rejects_invalid_state():
    response = client.post("/solve/sort", json={"flasks": [["a", "b"]], "capacity": 4})
    assert response.status_code == 400


def test_trap_solver_endpoint():
    response = client.post("/solve/trap", json={"opened": ["....."] * 5, "mode": "avoid"})
    assert response.status_code == 200
    assert response.json()["cell"] == {"row": 0, "col": 0}


def test_tetra_solver_endpoint():
    response = client.post("/solve/tetra", json={
        "board": ["000000000"] * 9,
        "pieces": [["1"], ["1"], ["1"]],
    })
    assert response.status_code == 200
    assert [p["status"] for p in response.json()["placements"]] == ["placed"] * 3


def test_flower_solver_endpoint():
    board = ["red", "yellow", "purple"] + [None] * 32
    response = client.post("/solve/flower", json={"board": board})
    assert response.status_code == 200
    assert response.json()["used_combinations"] == [1]


def test_calc_solver_endpoint():
    response = client.post("/solve/calc", json={
        "tier": 1, "mode": "time", "buildTimeSec": 30, "speedupHours": 1
    })
    assert response.status_code == 200
    assert response.json()["units"] == 120


def test_flower_rejects_unstructured_cell():
    response = client.post("/solve/flower", json={"board": [[]] * 35})
    assert response.status_code == 400


def test_hex_solver_endpoint():
    cells = []
    radius = 2
    for q in range(-radius, radius + 1):
        for r in range(max(-radius, -q-radius), min(radius, -q+radius) + 1):
            d = max(abs(q), abs(r), abs(-q-r))
            st = "open"
            if d == radius:
                st = "locked" if q == 0 or r == 0 or q+r == 0 else "hidden"
            cells.append({"q":q,"r":r,"st":st,"stack":[]})
    response = client.post("/solve/hex", json={
        "radius": radius, "cells": cells, "tray": [[0,0],[1,1],[2,2]]
    })
    assert response.status_code == 200
    assert response.json()["ok"] is True


def test_capabilities_lists_all_solver_endpoints():
    body = client.get('/capabilities').json()
    assert set(body['solvers']) == {'sort','trap','tetra','flower','calc','hex'}


def test_solver_endpoints_require_configured_api_token(monkeypatch):
    import app.main as main_module
    monkeypatch.setattr(main_module, 'API_TOKEN', 'test-secret')
    payload = {'tier': 1, 'mode': 'buff', 'powerBuff': 10}
    denied = client.post('/solve/calc', json=payload)
    allowed = client.post('/solve/calc', json=payload, headers={'Authorization':'Bearer test-secret'})
    assert denied.status_code == 401
    assert allowed.status_code == 200


def test_trap_create_mode_api():
    response = client.post('/solve/trap', json={
        'opened': ['.....'] * 5, 'mode': 'create', 'scheme': 1
    })
    assert response.status_code == 200
    assert response.json()['scheme'] == 1