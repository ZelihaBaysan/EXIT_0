import pytest
import json
import uuid
from fastapi.testclient import TestClient
from app.main import app
from app.database import SessionLocal
from app.models import Scene, GameSession, Choice, DecisionLog, Item, SessionItem, Evidence, SessionEvidence
from app.services.decision_engine import DecisionEngine
from app.services.story_engine import StoryEngine
from app.services.what_if import simulate_what_if
from app.services.bayes import update_bayes_posterior
from app.config import INITIAL_BAYES_PRIORS

client = TestClient(app)


@pytest.fixture
def db():
    session = SessionLocal()
    created_sessions = []
    try:
        def track_session(sess):
            created_sessions.append(sess.id)
            return sess

        session.track_session = track_session
        yield session
    finally:
        for sid in created_sessions:
            try:
                session.query(DecisionLog).filter(DecisionLog.session_id == sid).delete()
                session.query(SessionItem).filter(SessionItem.session_id == sid).delete()
                session.query(SessionEvidence).filter(SessionEvidence.session_id == sid).delete()
                session.query(GameSession).filter(GameSession.id == sid).delete()
                session.commit()
            except Exception:
                session.rollback()
        session.close()


def test_final_topsis_uses_real_criteria_and_not_default_fifty(db):
    """
    Verifies that FINAL_TOPSIS in control_final_dss_02 evaluates actual criteria scores
    instead of falling back to default 50.0 for all alternatives.
    """
    final_scene = db.query(Scene).filter(Scene.id == "control_final_dss_02").first()
    assert final_scene is not None
    assert final_scene.decision_method == "FINAL_TOPSIS"

    test_sess = GameSession(
        id=str(uuid.uuid4()),
        current_scene_id=final_scene.id,
        health=100.0,
        stress=10.0,
        energy=100.0,
        resources=50.0,
        information=30.0,
        group_cohesion=70.0,
        zone_stability=80.0,
    )
    db.track_session(test_sess)
    db.add(test_sess)
    db.commit()

    res = DecisionEngine.evaluate_scene_decision(final_scene, final_scene.choices, test_sess)

    # 1. Raw matrix must not be all 50.0
    raw_matrix = res["details"]["raw_matrix"]
    assert len(raw_matrix) == 5
    for row in raw_matrix:
        assert not all(val == 50.0 for val in row), "Final criteria collapsed to default 50.0!"

    # 2. Closeness scores must be distinct and non-zero
    scores = [r["score"] for r in res["ranking"]]
    assert len(set(scores)) > 1, "Scores must not be identical across all alternatives."

    # 3. Check mathematically expected best alternative (True Ending)
    assert res["recommended_choice_id"] == "choice_ending_true"
    assert round(res["ranking"][0]["score"], 2) == 0.63

    # 4. Check cost criteria properly represented (ethical_cost & failure_risk)
    purge_alt = next(r for r in res["ranking"] if r["choice_id"] == "choice_ending_purge")
    true_alt = next(r for r in res["ranking"] if r["choice_id"] == "choice_ending_true")
    assert true_alt["score"] > purge_alt["score"]


def test_locked_choices_not_recommended_by_eden(db):
    """
    Verifies that an alternative with unmet conditions (e.g. med_use_kit requiring first_aid_kit)
    is excluded from EDEN's recommendations and ranking.
    """
    scene = db.query(Scene).filter(Scene.id == "triage_injury_03").first()
    assert scene is not None

    sess_locked = GameSession(
        id=str(uuid.uuid4()),
        current_scene_id=scene.id,
        health=80.0,
        stress=20.0,
        energy=70.0,
        resources=30.0,
        information=10.0,
        group_cohesion=50.0,
        zone_stability=60.0,
    )
    db.track_session(sess_locked)
    db.add(sess_locked)
    db.commit()

    resp = client.get(f"/api/sessions/{sess_locked.id}/analysis")
    assert resp.status_code == 200
    data = resp.json()

    # med_use_kit MUST NOT be recommended when locked
    assert data["recommended_choice_id"] != "med_use_kit"
    assert data["recommended_choice_id"] == "med_improvise"

    ranked_ids = [r["choice_id"] for r in data["ranking"]]
    assert "med_use_kit" not in ranked_ids, "Locked choice must not appear in feasible ranking pool"


def test_unlocked_choice_evaluates_when_condition_met(db):
    """
    Verifies that when the required item is present in inventory,
    the unlocked choice enters the recommendation pool and can be recommended.
    """
    scene = db.query(Scene).filter(Scene.id == "triage_injury_03").first()
    item = db.query(Item).filter(Item.code == "first_aid_kit").first()
    assert item is not None

    sess_unlocked = GameSession(
        id=str(uuid.uuid4()),
        current_scene_id=scene.id,
        health=80.0,
        stress=20.0,
        energy=70.0,
        resources=30.0,
        information=10.0,
        group_cohesion=50.0,
        zone_stability=60.0,
    )
    db.track_session(sess_unlocked)
    db.add(sess_unlocked)
    db.commit()

    db.add(SessionItem(session_id=sess_unlocked.id, item_id=item.id, quantity=1))
    db.commit()

    resp = client.get(f"/api/sessions/{sess_unlocked.id}/analysis")
    assert resp.status_code == 200
    data = resp.json()

    # Now that the condition is met, med_use_kit should be feasible and recommended
    assert data["recommended_choice_id"] == "med_use_kit"
    ranked_ids = [r["choice_id"] for r in data["ranking"]]
    assert "med_use_kit" in ranked_ids


def test_empty_or_all_locked_choices_handled_safely(db):
    """
    Verifies that if no choices are available, DecisionEngine produces
    a graceful, non-crashing structured response.
    """
    scene = db.query(Scene).first()
    sess = GameSession(
        id=str(uuid.uuid4()),
        current_scene_id=scene.id,
        health=100.0,
        stress=10.0,
        energy=100.0,
        resources=50.0,
        information=10.0,
        group_cohesion=50.0,
        zone_stability=50.0,
    )
    db.track_session(sess)
    db.add(sess)
    db.commit()

    res = DecisionEngine.evaluate_scene_decision(scene, [], sess)
    assert res is not None
    assert res["recommended_choice_id"] is None
    assert res["ranking"] == []
    assert "DİKKAT" in res["dynamic_notice"]


def test_what_if_rejects_foreign_scene_choice(db):
    """
    Verifies that What-If analysis rejects an alternate choice that belongs
    to a different scene with an HTTP 400 Bad Request.
    """
    sess = GameSession(
        id=str(uuid.uuid4()),
        current_scene_id="assembly_02",
        health=100.0,
        stress=10.0,
        energy=100.0,
        resources=50.0,
        information=20.0,
        group_cohesion=70.0,
        zone_stability=80.0,
    )
    db.track_session(sess)
    db.add(sess)
    db.commit()

    d_log = DecisionLog(
        session_id=sess.id,
        scene_id="assembly_01",
        selected_choice_id="assembly_inspect_clocks",
        method_used="TOPSIS",
        state_before_json=json.dumps({"health": 100, "stress": 10}),
        state_after_json=json.dumps({"health": 95, "stress": 20}),
    )
    db.add(d_log)
    db.commit()

    # Pick a choice from another scene
    foreign_choice = db.query(Choice).filter(Choice.scene_id != "assembly_01").first()
    assert foreign_choice is not None

    resp = client.post(
        f"/api/sessions/{sess.id}/what-if",
        json={"decision_log_id": d_log.id, "alternate_choice_id": foreign_choice.id},
    )
    assert resp.status_code == 400
    assert "ait değil" in resp.json()["detail"]


def test_what_if_session_immutability(db):
    """
    Verifies that running a valid What-If analysis leaves the active GameSession state unchanged.
    """
    sess = GameSession(
        id=str(uuid.uuid4()),
        current_scene_id="assembly_02",
        health=85.0,
        stress=35.0,
        energy=65.0,
        resources=25.0,
        information=40.0,
        group_cohesion=55.0,
        zone_stability=70.0,
    )
    db.track_session(sess)
    db.add(sess)
    db.commit()

    d_log = DecisionLog(
        session_id=sess.id,
        scene_id="assembly_01",
        selected_choice_id="assembly_inspect_clocks",
        method_used="TOPSIS",
        state_before_json=json.dumps({"health": 100, "stress": 10, "energy": 90, "resources": 30, "information": 20, "group_cohesion": 60, "zone_stability": 80}),
        state_after_json=json.dumps({"health": 85, "stress": 35, "energy": 65, "resources": 25, "information": 40, "group_cohesion": 55, "zone_stability": 70}),
    )
    db.add(d_log)
    db.commit()

    # Valid alternative choice from assembly_01
    alt_choice = db.query(Choice).filter(Choice.scene_id == "assembly_01", Choice.id != "assembly_inspect_clocks").first()
    assert alt_choice is not None

    resp = client.post(
        f"/api/sessions/{sess.id}/what-if",
        json={"decision_log_id": d_log.id, "alternate_choice_id": alt_choice.id},
    )
    assert resp.status_code == 200

    # Verify session in DB has NOT been altered
    db.refresh(sess)
    assert sess.health == 85.0
    assert sess.stress == 35.0
    assert sess.current_scene_id == "assembly_02"


def test_bayes_evidence_update_and_notice(db):
    """
    Verifies that discovering 'looped_safe_zone' updates Bayesian threat posteriors
    and triggers the appropriate dynamic notice.
    """
    ev = db.query(Evidence).filter(Evidence.code == "looped_safe_zone").first()
    assert ev is not None
    liks = json.loads(ev.likelihoods_json)

    post = update_bayes_posterior(INITIAL_BAYES_PRIORS, liks)
    # false_safe_zone posterior must significantly increase
    assert post["false_safe_zone"] > INITIAL_BAYES_PRIORS["false_safe_zone"]
    assert round(post["false_safe_zone"], 2) == 0.37

    # Notice triggered in assembly escape scenes
    scene = db.query(Scene).filter(Scene.id == "assembly_02").first()
    sess = GameSession(
        id=str(uuid.uuid4()),
        current_scene_id=scene.id,
        health=100.0,
        stress=10.0,
        energy=100.0,
        resources=50.0,
        information=20.0,
        group_cohesion=70.0,
        zone_stability=80.0,
        bayes_posterior_json=json.dumps(post),
    )
    db.track_session(sess)
    db.add(sess)
    db.commit()

    db.add(SessionEvidence(session_id=sess.id, evidence_id=ev.id))
    db.commit()
    db.refresh(sess)

    res = DecisionEngine.evaluate_scene_decision(scene, scene.choices, sess)
    assert res.get("dynamic_notice") is not None
    assert "looped_safe_zone" in res["dynamic_notice"]

    later_scene = db.get(Scene, "archive_01")
    later = DecisionEngine.evaluate_scene_decision(later_scene, later_scene.choices, sess)
    assert not later.get("dynamic_notice")
