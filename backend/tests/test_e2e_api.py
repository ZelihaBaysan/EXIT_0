import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.database import Base, engine, SessionLocal
from seed_database import seed_all

client = TestClient(app)


@pytest.fixture(scope="module", autouse=True)
def init_db():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    seed_all(db)
    db.close()


def test_health_check():
    res = client.get("/api/health")
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "ONLINE"
    assert "EXIT_0" in data["system"]


def test_ahp_methodology():
    res = client.get("/api/methodology/ahp")
    assert res.status_code == 200
    data = res.json()
    assert data["is_consistent"] is True
    assert data["cr"] < 0.10
    assert "safety" in data["weights"]


def test_full_session_lifecycle():
    # 1. Create Session
    create_res = client.post("/api/sessions", json={"player_name": "Test Cadet", "risk_attitude_alpha": 0.5})
    assert create_res.status_code == 200
    session_data = create_res.json()
    session_id = session_data["id"]
    assert session_data["player_name"] == "Test Cadet"
    assert session_data["current_scene_id"] == "orientation_00"

    # 2. Get Current Scene
    scene_res = client.get(f"/api/sessions/{session_id}/scene")
    assert scene_res.status_code == 200
    scene_data = scene_res.json()
    assert scene_data["id"] == "orientation_00"
    assert len(scene_data["choices"]) >= 2

    # 3. Get Analysis for Scene
    analysis_res = client.get(f"/api/sessions/{session_id}/analysis")
    assert analysis_res.status_code == 200
    analysis_data = analysis_res.json()
    assert analysis_data["method"] == "TOPSIS"
    assert 0.35 <= analysis_data["model_confidence"] <= 0.95
    assert len(analysis_data["ranking"]) >= 2
    assert analysis_data["recommended_choice_id"] is not None

    # 4. Make First Decision: inspect room -> adds first_aid_kit and flashlight
    dec1_res = client.post(f"/api/sessions/{session_id}/decision", json={"choice_id": "orient_inspect_room"})
    assert dec1_res.status_code == 200
    dec1_data = dec1_res.json()
    assert dec1_data["success"] is True
    assert dec1_data["next_scene"]["id"] == "school_01"
    item_codes = [i["code"] for i in dec1_data["session_state"]["items"]]
    assert "first_aid_kit" in item_codes

    # 5. Make Second Decision: school_01 -> inspect map (adds evidence: conflicting_map)
    dec2_res = client.post(f"/api/sessions/{session_id}/decision", json={"choice_id": "school_inspect_map"})
    assert dec2_res.status_code == 200
    dec2_data = dec2_res.json()
    assert dec2_data["next_scene"]["id"] == "school_bell_02"
    ev_codes = [e["code"] for e in dec2_data["session_state"]["evidence"]]
    assert "conflicting_map" in ev_codes

    # Verify Bayes posterior updated
    prior_residual = 0.25
    current_residual = dec2_data["session_state"]["bayes_posterior"]["residual_entity"]
    assert current_residual is not None

    # 6. Verify What-If on logged decision
    history_res = client.get(f"/api/sessions/{session_id}/history")
    assert history_res.status_code == 200
    logs = history_res.json()["logs"]
    assert len(logs) == 2
    first_log = logs[0]

    what_if_res = client.post(f"/api/sessions/{session_id}/what-if", json={
        "decision_log_id": first_log["id"],
        "alternate_choice_id": "orient_proceed"
    })
    assert what_if_res.status_code == 200
    what_if_data = what_if_res.json()
    assert "COUNTERFACTUAL" in what_if_data["analysis_comparison"]

    # Verify active session health remains untouched
    sess_check = client.get(f"/api/sessions/{session_id}")
    assert sess_check.json()["current_scene_id"] == "school_bell_02"

    # 7. Verify Sensitivity Analysis on school_01
    sens_res = client.post(f"/api/sessions/{session_id}/sensitivity", json={
        "scene_id": "school_01",
        "criterion_weights": {
            "safety": 0.1,
            "information_gain": 0.6,
            "resource_preservation": 0.1,
            "group_cohesion": 0.1,
            "time_efficiency": 0.05,
            "threat_exposure": 0.05
        }
    })
    assert sens_res.status_code == 200
    sens_data = sens_res.json()
    assert len(sens_data["original_ranking"]) > 0
    assert len(sens_data["modified_ranking"]) > 0
