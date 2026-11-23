import pytest
from app.database import SessionLocal, Base, engine
from app.services.story_engine import StoryEngine
from app.services.what_if import simulate_what_if
from app.models import GameSession, DecisionLog, Choice
from seed_database import seed_all


@pytest.fixture(scope="module")
def setup_db():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    seed_all(db)
    yield db
    db.close()


def test_story_progression_and_what_if_immutability(setup_db):
    db = setup_db
    session = StoryEngine.create_session(db, player_name="Pathfinder")

    # Step 1: Orientation -> School
    StoryEngine.process_decision(db, session, "orient_proceed")
    assert session.current_scene_id == "school_01"

    # Step 2: School -> Bell
    StoryEngine.process_decision(db, session, "school_inspect_map")
    assert session.current_scene_id == "school_bell_02"
    ev_codes = [se.evidence.code for se in session.evidence if se.evidence]
    assert "conflicting_map" in ev_codes

    # Step 3: Bell (Hurwicz) -> Stairs
    StoryEngine.process_decision(db, session, "bell_freeze")
    assert session.current_scene_id == "school_stairs_03"

    # Snapshot session state before What-if test
    db.refresh(session)
    session_health_before = session.health
    session_info_before = session.information
    session_scene_before = session.current_scene_id

    # Find the DecisionLog for school_01
    log = db.query(DecisionLog).filter(
        DecisionLog.session_id == session.id, DecisionLog.scene_id == "school_01"
    ).first()
    assert log is not None

    # Alternate choice: school_maintenance_door
    alt_choice = db.query(Choice).filter(Choice.id == "school_maintenance_door").first()
    assert alt_choice is not None

    # Run What-If simulation
    what_if_res = simulate_what_if(log, alt_choice)
    assert what_if_res is not None
    assert "COUNTERFACTUAL" in what_if_res["analysis_comparison"]
    assert what_if_res["counterfactual_choice_id"] == "school_maintenance_door"

    # CRITICAL CHECK: Verify active session was NOT mutated!
    db.refresh(session)
    assert session.health == session_health_before
    assert session.information == session_info_before
    assert session.current_scene_id == session_scene_before
