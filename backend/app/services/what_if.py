import json
from typing import Dict, Any, Optional
from .effect_engine import EffectEngine


def simulate_what_if(
    decision_log: Any,
    alternate_choice: Any,
    scene_lookup: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """
    Simulates a counterfactual 'What-if' branch for a logged decision WITHOUT mutating the active session.

    Args:
        decision_log: DecisionLog DB record or dict containing state_before_json, state_after_json, etc.
        alternate_choice: Choice DB record or dict for the alternative branch
        scene_lookup: Optional dict of scene_id -> scene_title

    Returns:
        Dict containing actual vs counterfactual comparisons, stat deltas, and hypothetical downstream scene.
    """
    # 0. Validate scene compatibility
    d_scene = getattr(decision_log, "scene_id", None)
    if d_scene is None and isinstance(decision_log, dict):
        d_scene = decision_log.get("scene_id")
    alt_scene = getattr(alternate_choice, "scene_id", None)
    if alt_scene is None and isinstance(alternate_choice, dict):
        alt_scene = alternate_choice.get("scene_id")
    if d_scene and alt_scene and d_scene != alt_scene:
        raise ValueError(f"Alternate choice '{getattr(alternate_choice, 'id', '')}' does not belong to scene '{d_scene}'.")

    # 1. Recover state_before
    raw_before = getattr(decision_log, "state_before_json", None)
    if raw_before is None and isinstance(decision_log, dict):
        raw_before = decision_log.get("state_before_json")

    state_before = json.loads(raw_before) if isinstance(raw_before, str) else dict(raw_before or {})

    # 2. Recover actual state_after
    raw_after = getattr(decision_log, "state_after_json", None)
    if raw_after is None and isinstance(decision_log, dict):
        raw_after = decision_log.get("state_after_json")

    actual_state_after = json.loads(raw_after) if isinstance(raw_after, str) else dict(raw_after or {})

    # 3. Parse alternate choice
    alt_effects = getattr(alternate_choice, "effects_json", None)
    if alt_effects is None and isinstance(alternate_choice, dict):
        alt_effects = alternate_choice.get("effects_json")
    if isinstance(alt_effects, str):
        try:
            alt_effects = json.loads(alt_effects)
        except Exception:
            alt_effects = {}

    # 4. In-memory simulation of counterfactual state
    counterfactual_state_after = EffectEngine.apply_effects(alt_effects, state_before)

    # 5. Extract scores from ranking if available
    ranking_json = getattr(decision_log, "ranking_json", None)
    if ranking_json is None and isinstance(decision_log, dict):
        ranking_json = decision_log.get("ranking_json")
    ranking = json.loads(ranking_json) if isinstance(ranking_json, str) else (ranking_json or [])

    actual_choice_id = getattr(decision_log, "selected_choice_id", "")
    actual_score = getattr(decision_log, "selected_score", None)

    alt_id = getattr(alternate_choice, "id", "")
    alt_label = getattr(alternate_choice, "label", alt_id)
    hypothetical_next_scene = getattr(alternate_choice, "next_scene_id", None)

    counterfactual_score = None
    if isinstance(ranking, list):
        for item in ranking:
            if item.get("choice_id") == alt_id:
                counterfactual_score = item.get("score")
                break

    # 6. Calculate stat differences (counterfactual - actual)
    stat_keys = ["health", "stress", "energy", "resources", "information", "group_cohesion", "zone_stability", "time_remaining_minutes"]
    stat_differences = {}
    for k in stat_keys:
        act_val = float(actual_state_after.get(k, 0))
        cf_val = float(counterfactual_state_after.get(k, 0))
        delta = round(cf_val - act_val, 2)
        if delta != 0.0:
            stat_differences[k] = delta

    # 7. Formulate comparative analysis
    next_title = hypothetical_next_scene
    if scene_lookup and hypothetical_next_scene in scene_lookup:
        next_title = f"{hypothetical_next_scene} ({scene_lookup[hypothetical_next_scene]})"

    score_diff_text = ""
    if actual_score is not None and counterfactual_score is not None:
        diff = round(counterfactual_score - actual_score, 4)
        if diff > 0:
            score_diff_text = f"Karşı-olgusal alternatifin anlık model uygunluk puanı {counterfactual_score:.2f}, fiili seçime ({actual_score:.2f}) kıyasla +{diff:.2f} daha yüksekti."
        elif diff < 0:
            score_diff_text = f"Fiili seçim ({actual_score:.2f}), alternatif seçeneğe ({counterfactual_score:.2f}) kıyasla daha yüksek bir anlık model puanına sahipti."
        else:
            score_diff_text = f"Her iki seçeneğin anlık model uygunluk puanı denkti ({actual_score:.2f})."

    analysis_comparison = (
        f"COUNTERFACTUAL / WHAT-IF KARŞI-OLGUSAL SİMÜLASYONU: Eğer '{alt_label}' seçilmiş olsaydı, simülasyon akışı '{next_title}' sahnesine dallanacaktı. "
        f"{score_diff_text} Bu analiz mevcut oyun durumunu kalıcı olarak DEĞİŞTİRMEZ; geriye dönük karar desteği projeksiyonudur."
    )

    return {
        "decision_log_id": getattr(decision_log, "id", 0),
        "scene_id": getattr(decision_log, "scene_id", ""),
        "actual_choice_id": actual_choice_id,
        "actual_choice_label": getattr(decision_log, "selected_choice_id", "Fiili Seçim"),
        "actual_score": actual_score,
        "actual_state_after": actual_state_after,
        "counterfactual_choice_id": alt_id,
        "counterfactual_choice_label": alt_label,
        "counterfactual_score": counterfactual_score,
        "counterfactual_state_after": counterfactual_state_after,
        "hypothetical_next_scene_id": hypothetical_next_scene,
        "stat_differences": stat_differences,
        "analysis_comparison": analysis_comparison,
    }
