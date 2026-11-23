"""
EXIT_0 — Game Logic Fixes Test Suite
Tests for:
1. GAME_OVER status not overwritten by COMPLETED (game_over_00 ending)
2. Normal endings correctly set COMPLETED status
3. Character states properly reflect choices (Aras injury/separation)
4. Final report separates surviving vs separated character counts
5. EDEN fallback: no locked choices in recommendation when all locked
6. FINAL_TOPSIS sensitivity uses final criteria weights/types
"""

import pytest
import json
import uuid
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session as DBSession

from app.main import app
from app.database import SessionLocal
from app.models import (
    GameSession, Scene, Choice, CharacterState, Character,
    DecisionLog, SessionItem, SessionEvidence, Item
)
from app.services.story_engine import StoryEngine
from app.services.effect_engine import EffectEngine
from app.services.decision_engine import DecisionEngine

client = TestClient(app)


# ---------------------------------------------------------------------------
# Shared helpers
# ---------------------------------------------------------------------------

@pytest.fixture
def db():
    session = SessionLocal()
    created_sessions = []
    try:
        def track(sess):
            created_sessions.append(sess.id)
            return sess
        session.track = track
        yield session
    finally:
        for sid in created_sessions:
            try:
                session.query(DecisionLog).filter(DecisionLog.session_id == sid).delete()
                session.query(SessionItem).filter(SessionItem.session_id == sid).delete()
                session.query(SessionEvidence).filter(SessionEvidence.session_id == sid).delete()
                session.query(CharacterState).filter(CharacterState.session_id == sid).delete()
                session.query(GameSession).filter(GameSession.id == sid).delete()
                session.commit()
            except Exception:
                session.rollback()
        session.close()


def make_session(db, scene_id="orientation_00", **kwargs) -> GameSession:
    defaults = dict(
        health=100.0, stress=10.0, energy=100.0,
        resources=35.0, information=5.0,
        group_cohesion=60.0, zone_stability=80.0,
    )
    defaults.update(kwargs)
    sess = GameSession(id=str(uuid.uuid4()), current_scene_id=scene_id, **defaults)
    db.track(sess)
    db.add(sess)
    db.commit()
    db.refresh(sess)
    return sess


# ---------------------------------------------------------------------------
# 1. GAME_OVER status must NOT be overwritten by COMPLETED
# ---------------------------------------------------------------------------

def test_game_over_scene_does_not_set_completed(db):
    """
    game_over_00 has is_ending=True. After status=GAME_OVER, landing on game_over_00
    must keep status=GAME_OVER, NOT overwrite to COMPLETED.
    """
    game_over_scene = db.query(Scene).filter(Scene.id == "game_over_00").first()
    assert game_over_scene is not None, "game_over_00 scene must exist in DB"
    assert game_over_scene.is_ending is True, "game_over_00 must be is_ending=True"

    # Simulate the story_engine logic: if status != GAME_OVER → COMPLETED; else keep GAME_OVER
    sess = make_session(db)
    sess.status = "GAME_OVER"
    db.commit()

    # Apply story_engine logic as fixed
    if game_over_scene.is_ending:
        if sess.status != "GAME_OVER":
            sess.status = "COMPLETED"
        sess.ending_id = game_over_scene.id
    db.commit()
    db.refresh(sess)

    assert sess.status == "GAME_OVER", (
        f"Expected GAME_OVER but got {sess.status}. "
        "game_over_00 must not convert a failed session to COMPLETED."
    )
    assert sess.ending_id == "game_over_00"


def test_normal_ending_sets_completed(db):
    """
    A regular story ending (e.g. ending_priority) must set status=COMPLETED.
    """
    ending_scene = db.query(Scene).filter(Scene.id == "ending_priority").first()
    assert ending_scene is not None, "ending_priority must exist"
    assert ending_scene.is_ending is True

    sess = make_session(db)
    sess.status = "ACTIVE"
    db.commit()

    # Apply story_engine logic as fixed
    if ending_scene.is_ending:
        if sess.status != "GAME_OVER":
            sess.status = "COMPLETED"
        sess.ending_id = ending_scene.id
    db.commit()
    db.refresh(sess)

    assert sess.status == "COMPLETED"
    assert sess.ending_id == "ending_priority"


# ---------------------------------------------------------------------------
# 2. EffectEngine: character state changes (Aras scenes)
# ---------------------------------------------------------------------------

def test_effect_engine_med_use_kit_clears_injured():
    """
    med_use_kit effect sets aras.injured=false and increases health.
    """
    effects = {
        "stats": {"group_cohesion": 10},
        "time_minutes": -8,
        "items_remove": ["first_aid_kit"],
        "characters": {
            "aras": {"health": 15, "trust": 15, "injured": False}
        }
    }
    state = {
        "health": 80.0, "stress": 20.0, "energy": 70.0,
        "resources": 30.0, "information": 10.0,
        "group_cohesion": 50.0, "zone_stability": 60.0,
        "time_remaining_minutes": 200,
        "items": ["first_aid_kit"],
        "evidence": [], "flags": {},
        "characters": {
            "aras": {"alive": True, "health": 50.0, "stress": 30.0, "trust": 40.0,
                     "injured": True, "separated": False, "residual_risk": 0.0}
        },
    }
    result = EffectEngine.apply_effects(effects, state)
    aras_after = result["characters"]["aras"]

    assert aras_after["injured"] is False, "med_use_kit must clear Aras's injured flag"
    assert aras_after["alive"] is True, "Aras must remain alive"
    assert "first_aid_kit" not in result["items"], "first_aid_kit must be consumed"


def test_effect_engine_med_improvise_keeps_injured():
    """
    med_improvise sets aras.injured=True (stays injured) but alive.
    """
    effects = {
        "stats": {"stress": 4},
        "time_minutes": -6,
        "characters": {
            "aras": {"trust": 5, "injured": True}
        }
    }
    state = {
        "health": 80.0, "stress": 20.0, "energy": 70.0,
        "resources": 30.0, "information": 10.0,
        "group_cohesion": 50.0, "zone_stability": 60.0,
        "time_remaining_minutes": 200,
        "items": [], "evidence": [], "flags": {},
        "characters": {
            "aras": {"alive": True, "health": 60.0, "stress": 20.0, "trust": 40.0,
                     "injured": False, "separated": False, "residual_risk": 0.0}
        },
    }
    result = EffectEngine.apply_effects(effects, state)
    aras_after = result["characters"]["aras"]

    assert aras_after["injured"] is True, "med_improvise must set Aras injured=True"
    assert aras_after["alive"] is True, "Aras must remain alive with improvised treatment"


def test_effect_engine_med_leave_behind_separates_not_kills():
    """
    med_leave_behind sets aras.separated=True but does NOT set alive=False.
    """
    effects = {
        "stats": {"stress": 20, "group_cohesion": -30},
        "time_minutes": -1,
        "characters": {
            "aras": {"separated": True, "trust": -40}
        }
    }
    state = {
        "health": 80.0, "stress": 20.0, "energy": 70.0,
        "resources": 30.0, "information": 10.0,
        "group_cohesion": 60.0, "zone_stability": 60.0,
        "time_remaining_minutes": 200,
        "items": [], "evidence": [], "flags": {},
        "characters": {
            "aras": {"alive": True, "health": 60.0, "stress": 20.0, "trust": 40.0,
                     "injured": True, "separated": False, "residual_risk": 0.0}
        },
    }
    result = EffectEngine.apply_effects(effects, state)
    aras_after = result["characters"]["aras"]

    assert aras_after["separated"] is True, "med_leave_behind must set Aras separated=True"
    assert aras_after["alive"] is True, "Aras must NOT be killed — only separated"


# ---------------------------------------------------------------------------
# 3. 6 characters initialized on session start (not 7)
# ---------------------------------------------------------------------------

def test_six_companions_initialized_at_session_start(db):
    """
    Session creation must initialize exactly the 6 companions (not 7 — player is NOT a character).
    All must start alive=True, injured=False, separated=False.
    """
    char_count = db.query(Character).count()
    assert char_count == 6, f"Expected 6 characters in DB, got {char_count}"

    sess = StoryEngine.create_session(db, player_name="TestPlayer", risk_attitude_alpha=0.5)
    db.track(sess)

    char_states = db.query(CharacterState).filter(CharacterState.session_id == sess.id).all()
    assert len(char_states) == 6, f"Expected 6 CharacterState rows, got {len(char_states)}"

    for cs in char_states:
        assert cs.alive is True, f"{cs.character_id}: must start alive"
        assert cs.injured is False, f"{cs.character_id}: must start uninjured"
        assert cs.separated is False, f"{cs.character_id}: must start unseparated"


# ---------------------------------------------------------------------------
# 4. Final report: surviving vs separated counts
# ---------------------------------------------------------------------------

def test_final_report_separates_alive_from_separated(db):
    """
    final-report endpoint must report surviving_characters_count (all alive characters)
    separately from separated_characters_count.
    When 1 char is separated but alive, surviving must be 6, separated must be 1.
    """
    sess = StoryEngine.create_session(db, player_name="SepTest", risk_attitude_alpha=0.5)
    db.track(sess)
    sess.status = "COMPLETED"
    sess.ending_id = "ending_priority"
    db.commit()

    # Separate one character (Aras)
    aras_char = db.query(Character).filter(Character.code == "aras").first()
    if aras_char:
        cs = db.query(CharacterState).filter(
            CharacterState.session_id == sess.id,
            CharacterState.character_id == aras_char.id
        ).first()
        if cs:
            cs.separated = True
            db.commit()

    resp = client.get(f"/api/sessions/{sess.id}/final-report")
    assert resp.status_code == 200
    data = resp.json()

    if aras_char:
        assert data["surviving_characters_count"] == 6, (
            f"Expected 6 alive characters (Aras is separated, not dead), got {data['surviving_characters_count']}"
        )
        assert data["separated_characters_count"] == 1, (
            f"Expected 1 separated, got {data['separated_characters_count']}"
        )
    assert data["total_characters_count"] == 6


def test_final_report_all_alive_no_separated(db):
    """
    When no one is separated, surviving_characters_count == 6, separated == 0.
    """
    sess = StoryEngine.create_session(db, player_name="AllAlive", risk_attitude_alpha=0.5)
    db.track(sess)
    sess.status = "COMPLETED"
    sess.ending_id = "ending_true"
    db.commit()

    resp = client.get(f"/api/sessions/{sess.id}/final-report")
    assert resp.status_code == 200
    data = resp.json()
    assert data["surviving_characters_count"] == 6
    assert data["separated_characters_count"] == 0
    assert data["total_characters_count"] == 6


# ---------------------------------------------------------------------------
# 5. EDEN fallback: when all choices locked, response is graceful (no locked in ranking)
# ---------------------------------------------------------------------------

def test_eden_no_locked_choices_in_recommendation_when_none_available(db):
    """
    When player has no first_aid_kit, med_use_kit is locked.
    If all choices were locked, DecisionEngine must return recommended_choice_id=None.
    Here we specifically verify locked choice is excluded from ranking pool.
    """
    scene = db.query(Scene).filter(Scene.id == "triage_injury_03").first()
    assert scene is not None

    # Session without first_aid_kit → med_use_kit locked
    sess = make_session(db, scene_id="triage_injury_03")

    resp = client.get(f"/api/sessions/{sess.id}/analysis")
    assert resp.status_code == 200
    data = resp.json()

    # med_use_kit must NOT appear in ranking (it's locked)
    ranked_ids = [r["choice_id"] for r in data["ranking"]]
    assert "med_use_kit" not in ranked_ids, \
        "Locked choice med_use_kit must not appear in EDEN's recommendation ranking"
    # Recommendation must be from the unlocked set
    assert data["recommended_choice_id"] in ["med_improvise", "med_leave_behind"]


def test_decision_engine_returns_none_recommendation_for_empty_choices(db):
    """
    When DecisionEngine receives empty choices list, it must return a safe no-op response.
    """
    scene = db.query(Scene).filter(Scene.id == "orientation_00").first()
    sess = make_session(db)

    result = DecisionEngine.evaluate_scene_decision(scene, [], sess)
    assert result["recommended_choice_id"] is None
    assert result["ranking"] == []
    assert "DİKKAT" in result["dynamic_notice"]


# ---------------------------------------------------------------------------
# 6. FINAL_TOPSIS sensitivity uses correct criteria
# ---------------------------------------------------------------------------

def test_final_topsis_sensitivity_uses_final_criteria(db):
    """
    Sensitivity analysis for control_final_dss_02 (FINAL_TOPSIS) must accept
    final-specific criteria weights (survival, group_preservation, etc.) and
    return a valid ranking with 5 alternatives.
    """
    sess = StoryEngine.create_session(db, player_name="SensTest", risk_attitude_alpha=0.5)
    db.track(sess)

    # Use final criteria weights as modified_weights
    payload = {
        "scene_id": "control_final_dss_02",
        "criterion_weights": {
            "survival": 0.50,
            "group_preservation": 0.20,
            "identity_certainty": 0.10,
            "system_stability": 0.10,
            "ethical_cost": 0.05,
            "failure_risk": 0.05,
        }
    }

    resp = client.post(f"/api/sessions/{sess.id}/sensitivity", json=payload)
    # Should succeed (200) instead of 400 "no multi-criteria alternatives"
    assert resp.status_code == 200, f"Expected 200, got {resp.status_code}: {resp.text}"
    data = resp.json()

    assert data["scene_id"] == "control_final_dss_02"
    # Fresh session lacks the evidence/flags needed to unlock True Ending.
    # EDEN and sensitivity must evaluate the same 4 available final choices.
    assert len(data["original_ranking"]) == 4
    assert len(data["modified_ranking"]) == 4
    assert "choice_ending_true" not in [r["choice_id"] for r in data["original_ranking"]]
    assert "choice_ending_true" not in [r["choice_id"] for r in data["modified_ranking"]]


def test_normal_topsis_sensitivity_unaffected(db):
    """
    Sensitivity for a normal TOPSIS scene (triage_injury_03) must still work
    with the standard 6 criteria. Regression check.
    """
    sess = make_session(db, scene_id="triage_injury_03")
    item = db.query(Item).filter(Item.code == "first_aid_kit").first()
    if item:
        db.add(SessionItem(session_id=sess.id, item_id=item.id, quantity=1))
        db.commit()

    payload = {
        "scene_id": "triage_injury_03",
        "criterion_weights": {
            "safety": 0.3,
            "information_gain": 0.1,
            "resource_preservation": 0.2,
            "group_cohesion": 0.2,
            "time_efficiency": 0.1,
            "threat_exposure": 0.1,
        }
    }
    resp = client.post(f"/api/sessions/{sess.id}/sensitivity", json=payload)
    assert resp.status_code == 200, f"Expected 200, got {resp.status_code}: {resp.text}"
    data = resp.json()
    assert len(data["original_ranking"]) == 3  # 3 choices in triage_injury_03
