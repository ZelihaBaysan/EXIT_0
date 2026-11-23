from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import GameSession, Scene
from ..schemas import SceneResponse, ChoiceSchema, ChoiceCriteriaSchema
from ..services.story_engine import StoryEngine

router = APIRouter(prefix="/api/sessions", tags=["Scenes"])


@router.get("/{session_id}/scene", response_model=SceneResponse)
def get_current_scene(session_id: str, db: Session = Depends(get_db)):
    session = db.query(GameSession).filter(GameSession.id == session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Oturum bulunamadı.")

    scene = db.query(Scene).filter(Scene.id == session.current_scene_id).first()
    if not scene:
        raise HTTPException(status_code=404, detail=f"Sahne '{session.current_scene_id}' bulunamadı.")

    evaluated_choices = StoryEngine.evaluate_choices_for_scene(db, scene, session)

    choices_schema = []
    for c in evaluated_choices:
        crit_schema = None
        if c.get("criteria"):
            crit_schema = ChoiceCriteriaSchema(**c["criteria"])

        choices_schema.append(ChoiceSchema(
            id=c["id"],
            scene_id=c["scene_id"],
            label=c["label"],
            description=c.get("description"),
            next_scene_id=c.get("next_scene_id"),
            order_index=c.get("order_index", 0),
            criteria=crit_schema,
            is_available=c.get("is_available", True),
            lock_reason=c.get("lock_reason"),
            payoff_matrix=c.get("payoff_matrix"),
            state_probabilities=c.get("state_probabilities"),
        ))

    return SceneResponse(
        id=scene.id,
        chapter=scene.chapter,
        title=scene.title,
        subtitle=scene.subtitle,
        narrative=scene.narrative,
        speaker=scene.speaker,
        zone=scene.zone,
        background_key=scene.background_key,
        scene_type=scene.scene_type,
        decision_method=scene.decision_method,
        is_ending=scene.is_ending,
        choices=choices_schema,
    )
