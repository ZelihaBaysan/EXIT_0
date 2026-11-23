from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import Optional, Dict
from ..database import get_db
from ..models import GameSession, Scene, Choice, DecisionLog
from ..schemas import (
    AnalysisResponse,
    DecisionRankItem,
    DecisionExplanation,
    WhatIfRequest,
    WhatIfResponse,
    SensitivityRequest,
    SensitivityResponse,
)
from ..services.decision_engine import DecisionEngine
from ..services.story_engine import StoryEngine
from ..services.what_if import simulate_what_if
from ..services.sensitivity import calculate_sensitivity
from ..services.ahp import get_default_ahp_weights

router = APIRouter(prefix="/api/sessions", tags=["Analysis"])


@router.get("/{session_id}/analysis", response_model=AnalysisResponse)
def get_decision_analysis(
    session_id: str,
    db: Session = Depends(get_db),
):
    session = db.query(GameSession).filter(GameSession.id == session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Oturum bulunamadı.")

    scene = db.query(Scene).filter(Scene.id == session.current_scene_id).first()
    if not scene:
        raise HTTPException(status_code=404, detail="Mevcut sahne bulunamadı.")

    # Only evaluate choices that satisfy current player conditions for recommendation
    # Do NOT fall back to locked choices — if none available, DecisionEngine handles gracefully
    choices_eval = StoryEngine.evaluate_choices_for_scene(db, scene, session)
    available_choices = [c["choice_obj"] for c in choices_eval if c["is_available"]]

    analysis = DecisionEngine.evaluate_scene_decision(scene, available_choices, session)

    ranking_items = [
        DecisionRankItem(
            choice_id=r["choice_id"],
            label=r["label"],
            score=r["score"],
            rank=r["rank"],
        )
        for r in analysis.get("ranking", [])
    ]

    exp_data = analysis.get("explanation", {})
    explanation = DecisionExplanation(
        summary=exp_data.get("summary", ""),
        advantages=exp_data.get("advantages", []),
        disadvantages=exp_data.get("disadvantages", []),
        criteria_weights=exp_data.get("criteria_weights", {}),
    )

    return AnalysisResponse(
        scene_id=analysis["scene_id"],
        method=analysis["method"],
        model_confidence=analysis["model_confidence"],
        recommended_choice_id=analysis["recommended_choice_id"],
        recommended_choice_label=analysis["recommended_choice_label"],
        ranking=ranking_items,
        explanation=explanation,
        dynamic_notice=analysis.get("dynamic_notice"),
        details=analysis.get("details"),
    )


@router.post("/{session_id}/what-if", response_model=WhatIfResponse)
def run_what_if_analysis(session_id: str, payload: WhatIfRequest, db: Session = Depends(get_db)):
    session = db.query(GameSession).filter(GameSession.id == session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Oturum bulunamadı.")

    d_log = db.query(DecisionLog).filter(
        DecisionLog.id == payload.decision_log_id, DecisionLog.session_id == session_id
    ).first()
    if not d_log:
        raise HTTPException(status_code=404, detail="Belirtilen karar kaydı bulunamadı.")

    alt_choice = db.query(Choice).filter(Choice.id == payload.alternate_choice_id).first()
    if not alt_choice:
        raise HTTPException(status_code=404, detail="Alternatif seçenek bulunamadı.")

    if alt_choice.scene_id != d_log.scene_id:
        raise HTTPException(
            status_code=400,
            detail=f"Alternatif seçenek ('{alt_choice.id}') bu karar kaydının ait olduğu sahneye ('{d_log.scene_id}') ait değil."
        )

    # Build scene lookup for readable labels
    scenes = db.query(Scene).all()
    scene_lookup = {s.id: s.title for s in scenes}

    result = simulate_what_if(d_log, alt_choice, scene_lookup)

    return WhatIfResponse(**result)


@router.post("/{session_id}/sensitivity", response_model=SensitivityResponse)
def run_sensitivity_analysis(session_id: str, payload: SensitivityRequest, db: Session = Depends(get_db)):
    session = db.query(GameSession).filter(GameSession.id == session_id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Oturum bulunamadı.")

    scene = db.query(Scene).filter(Scene.id == payload.scene_id).first()
    if not scene:
        raise HTTPException(status_code=404, detail="Sahne bulunamadı.")

    is_final_topsis = scene.decision_method == "FINAL_TOPSIS"
    if scene.decision_method not in ("TOPSIS", "FINAL_TOPSIS"):
        raise HTTPException(status_code=400, detail="Bu sahne için TOPSIS duyarlılık analizi uygulanamaz.")

    # Same availability rules as the actual EDEN recommendation.
    choices_eval = StoryEngine.evaluate_choices_for_scene(db, scene, session)
    unlocked_choice_ids = {
        entry["choice_obj"].id for entry in choices_eval if entry["is_available"]
    }

    # Alternatives list with criteria
    alts = []
    for ch in scene.choices:
        if ch.id not in unlocked_choice_ids:
            continue
        if is_final_topsis:
            # Final scene choices store criteria in effects_json / separate JSON field via seed
            # Read criteria from choice directly (they may be stored as extra_json or via criteria obj)
            crit = getattr(ch, "criteria", None)
            if crit is not None and not isinstance(crit, dict):
                # Try final-specific attrs first, then fall back to generic mapped attrs
                final_crit = {
                    "survival": getattr(crit, "survival", getattr(crit, "safety", 50.0)),
                    "group_preservation": getattr(crit, "group_preservation", getattr(crit, "information_gain", 50.0)),
                    "identity_certainty": getattr(crit, "identity_certainty", getattr(crit, "resource_preservation", 50.0)),
                    "system_stability": getattr(crit, "system_stability", getattr(crit, "group_cohesion", 50.0)),
                    "ethical_cost": getattr(crit, "ethical_cost", getattr(crit, "time_efficiency", 50.0)),
                    "failure_risk": getattr(crit, "failure_risk", getattr(crit, "threat_exposure", 50.0)),
                }
            else:
                # Build from effects_json extra_criteria if present, otherwise default
                final_crit = {
                    "survival": 50.0, "group_preservation": 50.0, "identity_certainty": 50.0,
                    "system_stability": 50.0, "ethical_cost": 50.0, "failure_risk": 50.0,
                }
            alts.append({"id": ch.id, "label": ch.label, "criteria": final_crit})
        elif ch.criteria:
            alts.append({
                "id": ch.id,
                "label": ch.label,
                "criteria": {
                    "safety": ch.criteria.safety,
                    "information_gain": ch.criteria.information_gain,
                    "resource_preservation": ch.criteria.resource_preservation,
                    "group_cohesion": ch.criteria.group_cohesion,
                    "time_efficiency": ch.criteria.time_efficiency,
                    "threat_exposure": ch.criteria.threat_exposure,
                },
            })

    if not alts:
        raise HTTPException(status_code=400, detail="Bu sahnede çok kriterli alternatif bulunmamaktadır.")

    if is_final_topsis:
        # Use final chapter criteria weights and types
        original_weights = {
            "survival": 0.25,
            "group_preservation": 0.20,
            "identity_certainty": 0.20,
            "system_stability": 0.15,
            "ethical_cost": 0.10,
            "failure_risk": 0.10,
        }
        final_criteria_types = {
            "survival": "BENEFIT",
            "group_preservation": "BENEFIT",
            "identity_certainty": "BENEFIT",
            "system_stability": "BENEFIT",
            "ethical_cost": "COST",
            "failure_risk": "COST",
        }
        sens_res = calculate_sensitivity(alts, original_weights, payload.criterion_weights, criteria_types=final_criteria_types)
    else:
        original_weights = get_default_ahp_weights()
        sens_res = calculate_sensitivity(alts, original_weights, payload.criterion_weights)

    orig_ranking = [
        DecisionRankItem(choice_id=r["choice_id"], label=r["label"], score=r["score"], rank=r["rank"])
        for r in sens_res["original_ranking"]
    ]
    mod_ranking = [
        DecisionRankItem(choice_id=r["choice_id"], label=r["label"], score=r["score"], rank=r["rank"])
        for r in sens_res["modified_ranking"]
    ]

    return SensitivityResponse(
        scene_id=scene.id,
        original_ranking=orig_ranking,
        modified_ranking=mod_ranking,
        original_recommendation=sens_res["original_recommendation"],
        new_recommendation=sens_res["new_recommendation"],
        recommendation_changed=sens_res["recommendation_changed"],
        explanation=sens_res["explanation"],
    )
