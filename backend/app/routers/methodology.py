from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import Scene
from ..schemas import AHPRequest, AHPResponse
from ..services.ahp import calculate_ahp
from ..services.topsis import calculate_topsis
from ..config import DEFAULT_AHP_MATRIX, CRITERIA_CODES, CRITERIA_TYPES

router = APIRouter(prefix="/api/methodology", tags=["Methodology"])


@router.get("/ahp", response_model=AHPResponse)
def get_default_ahp():
    """Returns the default expert AHP pairwise comparison matrix and consistency metrics."""
    result = calculate_ahp(DEFAULT_AHP_MATRIX, CRITERIA_CODES)
    return AHPResponse(**result)


@router.post("/ahp/calculate", response_model=AHPResponse)
def calculate_custom_ahp(payload: AHPRequest):
    """Calculates weights, lambda_max, CI, and CR for any user-submitted pairwise comparison matrix."""
    try:
        result = calculate_ahp(payload.matrix)
        return AHPResponse(**result)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/scenes/{scene_id}/topsis-details")
def get_scene_topsis_details(scene_id: str, db: Session = Depends(get_db)):
    """Provides full transparent step-by-step mathematical matrices for teaching/presentation."""
    scene = db.query(Scene).filter(Scene.id == scene_id).first()
    if not scene:
        raise HTTPException(status_code=404, detail="Sahne bulunamadı.")

    alts = []
    for ch in scene.choices:
        if ch.criteria:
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
        raise HTTPException(status_code=400, detail="Bu sahne TOPSIS alternatifleri içermiyor.")

    ahp_res = calculate_ahp(DEFAULT_AHP_MATRIX, CRITERIA_CODES)
    weights = ahp_res["weights"]

    topsis_res = calculate_topsis(alts, weights, CRITERIA_TYPES)

    return {
        "scene_id": scene.id,
        "scene_title": scene.title,
        "criteria_definitions": {
            code: {"type": CRITERIA_TYPES.get(code, "BENEFIT"), "weight": weights.get(code, 0.16)}
            for code in CRITERIA_CODES
        },
        "raw_matrix": topsis_res["raw_matrix"],
        "normalized_matrix": topsis_res["normalized_matrix"],
        "weighted_matrix": topsis_res["weighted_matrix"],
        "ideal_best": topsis_res["ideal_best"],
        "ideal_worst": topsis_res["ideal_worst"],
        "distances_plus": topsis_res["distances_plus"],
        "distances_minus": topsis_res["distances_minus"],
        "closeness": topsis_res["closeness"],
        "ranking": topsis_res["ranking"],
    }
