from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_demo_scenarios_creation():
    scenarios = ["assembly", "archive", "control", "school", "bell", "city"]
    for sc in scenarios:
        res = client.post(f"/api/sessions/demo/{sc}")
        assert res.status_code == 200, f"Demo scenario {sc} failed: {res.text}"
        data = res.json()
        assert "id" in data
        assert data["status"] == "ACTIVE"

def test_custom_ahp_calculation():
    # Valid matrix
    matrix = [
        [1.0, 2.0, 3.0, 2.0, 4.0, 2.0],
        [0.5, 1.0, 2.0, 1.0, 3.0, 1.0],
        [0.333, 0.5, 1.0, 0.5, 2.0, 0.5],
        [0.5, 1.0, 2.0, 1.0, 2.0, 0.5],
        [0.25, 0.333, 0.5, 0.5, 1.0, 0.333],
        [0.5, 1.0, 2.0, 2.0, 3.0, 1.0],
    ]
    res = client.post("/api/methodology/ahp/calculate", json={"matrix": matrix})
    assert res.status_code == 200
    data = res.json()
    assert "weights" in data
    assert "cr" in data
    assert data["cr"] < 0.10

def test_topsis_step_details():
    res = client.get("/api/methodology/scenes/school_01/topsis-details")
    assert res.status_code == 200
    data = res.json()
    assert "raw_matrix" in data
    assert "normalized_matrix" in data
    assert "weighted_matrix" in data
    assert "ideal_best" in data
    assert "ideal_worst" in data
    assert "distances_plus" in data
    assert "distances_minus" in data
    assert "ranking" in data
    assert len(data["ranking"]) > 0
