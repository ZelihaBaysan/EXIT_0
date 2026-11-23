import pytest
from app.database import SessionLocal, Base, engine
from app.services.story_engine import StoryEngine
from app.models import GameSession, DecisionLog, Scene
from seed_database import seed_all


@pytest.fixture(scope="module")
def setup_db():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    seed_all(db)
    yield db
    db.close()


def test_make_decision_and_logging(setup_db):
    db = setup_db
    session = StoryEngine.create_session(db, player_name="Test Subject")
    assert session.health == 100.0
    assert session.current_scene_id == "orientation_00"

    # Make first decision (inspect room)
    res = StoryEngine.process_decision(db, session, "orient_inspect_room")
    assert res["success"] is True

    # Check updated stats and inventory
    db.refresh(session)
    assert session.current_scene_id == "school_01"
    item_codes = [si.item.code for si in session.items if si.item]
    assert "first_aid_kit" in item_codes
    assert "flashlight" in item_codes

    # Check DecisionLog was written
    log = db.query(DecisionLog).filter(DecisionLog.session_id == session.id).first()
    assert log is not None
    assert log.scene_id == "orientation_00"
    assert log.selected_choice_id == "orient_inspect_room"
    assert log.state_before_json is not None
    assert log.state_after_json is not None


def test_reject_locked_or_invalid_choice(setup_db):
    db = setup_db
    session = StoryEngine.create_session(db, player_name="Test Subject")

    # Try choice that doesn't belong to current scene
    with pytest.raises(ValueError) as excinfo:
        StoryEngine.process_decision(db, session, "school_follow_exit")
    assert "does not belong" in str(excinfo.value)
