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
    assert {"tetra", "trap", "calc", "flower", "sort"} <= set(body["tasks"])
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
