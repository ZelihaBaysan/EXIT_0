from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import GameSession, Scene
from ..schemas import DecisionRequest, DecisionResponse, SceneResponse, ChoiceSchema, ChoiceCriteriaSchema
from ..services.story_engine import StoryEngine
from .sessions import format_session_state

router = APIRouter(prefix="/api/sessions", tags=["Decisions"])


@router.post("/{session_id}/decision", response_model=DecisionResponse)
def make_decision(session_id: str, payload: DecisionRequest, db: Session = Depends(get_db)):
    session = db.query(GameSession).filter(GameSession.id == session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Oturum bulunamadı.")

    if session.status != "ACTIVE":
        raise HTTPException(status_code=400, detail=f"Oturum aktif değil (Durum: {session.status}).")

    try:
        result = StoryEngine.process_decision(
            db=db,
            session=session,
            choice_id=payload.choice_id,
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    next_scene = result["next_scene"]
    evaluated_choices = StoryEngine.evaluate_choices_for_scene(db, next_scene, session)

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

    next_scene_resp = SceneResponse(
        id=next_scene.id,
        chapter=next_scene.chapter,
        title=next_scene.title,
        subtitle=next_scene.subtitle,
        narrative=next_scene.narrative,
        speaker=next_scene.speaker,
        zone=next_scene.zone,
        background_key=next_scene.background_key,
        scene_type=next_scene.scene_type,
        decision_method=next_scene.decision_method,
        is_ending=next_scene.is_ending,
        choices=choices_schema,
    )

    return DecisionResponse(
        success=True,
        choice_outcome=result.get("choice_outcome"),
        session_state=format_session_state(session),
        next_scene=next_scene_resp,
        followed_recommendation=result.get("followed_recommendation", False),
        regret=result.get("regret"),
    )
