import json
from typing import Dict, Any, List, Optional
from .ahp import get_default_ahp_weights
from .topsis import calculate_topsis
from .hurwicz import calculate_hurwicz
from .expected_value import calculate_expected_value
from .explainability import (
    compute_model_confidence,
    generate_topsis_explanation,
    generate_hurwicz_explanation,
    generate_expected_value_explanation,
)
from ..config import CRITERIA_TYPES


class DecisionEngine:
    """
    Coordinates multi-criteria, uncertainty, and risk decision methods for scenes.
    Dispatches to TOPSIS, HURWICZ, EXPECTED_VALUE, or FINAL_TOPSIS, computes model confidence,
    and formats explainable recommendations.
    """

    @classmethod
    def evaluate_scene_decision(
        cls,
        scene: Any,
        available_choices: List[Any],
        session: Any,
        custom_weights: Optional[Dict[str, float]] = None,
    ) -> Dict[str, Any]:
        """
        Calculates recommendation and rankings for the current scene and session state.
        """
        method = getattr(scene, "decision_method", "TOPSIS").upper()
        session_info = getattr(session, "information", 0.0)
        evidence_list = getattr(session, "evidence", [])
        evidence_count = len(evidence_list) if isinstance(evidence_list, list) else 0

        model_confidence = compute_model_confidence(session_info, evidence_count)
        dynamic_notice = None

        # Build state context
        state_ctx = {
            "health": getattr(session, "health", 100.0),
            "stress": getattr(session, "stress", 10.0),
            "energy": getattr(session, "energy", 100.0),
            "resources": getattr(session, "resources", 35.0),
            "information": session_info,
            "group_cohesion": getattr(session, "group_cohesion", 60.0),
            "zone_stability": getattr(session, "zone_stability", 80.0),
        }

        # Handle empty choices
        if not available_choices:
            return {
                "scene_id": getattr(scene, "id", ""),
                "method": method,
                "model_confidence": model_confidence,
                "recommended_choice_id": None,
                "recommended_choice_label": "Uygulanabilir alternatif bulunamadı",
                "ranking": [],
                "explanation": {
                    "summary": "Mevcut koşullar altında uygulanabilir bir alternatif bulunamadı.",
                    "advantages": [],
                    "disadvantages": ["Tüm seçenekler kilitli veya kısıtlanmış."],
                    "criteria_weights": {},
                },
                "dynamic_notice": "DİKKAT: Mevcut oturum durumunda uygulanabilir seçenek bulunamadı.",
                "details": None,
            }

        # Handle NARRATIVE
        if method == "NARRATIVE":
            first_choice = available_choices[0]
            rec_id = getattr(first_choice, "id", "")
            rec_label = getattr(first_choice, "label", "Devam Et")
            return {
                "scene_id": getattr(scene, "id", ""),
                "method": "NARRATIVE",
                "model_confidence": model_confidence,
                "recommended_choice_id": rec_id,
                "recommended_choice_label": rec_label,
                "ranking": [{"choice_id": rec_id, "label": rec_label, "score": 1.0, "rank": 1}],
                "explanation": {
                    "summary": "Bu aşama doğrudan hikaye ve simülasyon geçişi içermektedir.",
                    "advantages": ["Simülasyon akışını ilerletir"],
                    "disadvantages": [],
                    "criteria_weights": {},
                },
                "dynamic_notice": None,
                "details": None,
            }

        # 1. TOPSIS and FINAL_TOPSIS
        if method in ["TOPSIS", "FINAL_TOPSIS"]:
            # Prepare alternatives format
            alt_list = []
            for ch in available_choices:
                crit_obj = getattr(ch, "criteria", None)
                if method == "FINAL_TOPSIS":
                    if crit_obj is not None and not isinstance(crit_obj, dict):
                        crit_dict = {
                            "survival": getattr(crit_obj, "survival", getattr(crit_obj, "safety", 50.0)),
                            "group_preservation": getattr(crit_obj, "group_preservation", getattr(crit_obj, "information_gain", 50.0)),
                            "identity_certainty": getattr(crit_obj, "identity_certainty", getattr(crit_obj, "resource_preservation", 50.0)),
                            "system_stability": getattr(crit_obj, "system_stability", getattr(crit_obj, "group_cohesion", 50.0)),
                            "ethical_cost": getattr(crit_obj, "ethical_cost", getattr(crit_obj, "time_efficiency", 50.0)),
                            "failure_risk": getattr(crit_obj, "failure_risk", getattr(crit_obj, "threat_exposure", 50.0)),
                        }
                    elif isinstance(crit_obj, dict):
                        crit_dict = {
                            "survival": crit_obj.get("survival", crit_obj.get("safety", 50.0)),
                            "group_preservation": crit_obj.get("group_preservation", crit_obj.get("information_gain", 50.0)),
                            "identity_certainty": crit_obj.get("identity_certainty", crit_obj.get("resource_preservation", 50.0)),
                            "system_stability": crit_obj.get("system_stability", crit_obj.get("group_cohesion", 50.0)),
                            "ethical_cost": crit_obj.get("ethical_cost", crit_obj.get("time_efficiency", 50.0)),
                            "failure_risk": crit_obj.get("failure_risk", crit_obj.get("threat_exposure", 50.0)),
                        }
                    else:
                        crit_dict = {
                            "survival": 50.0, "group_preservation": 50.0, "identity_certainty": 50.0,
                            "system_stability": 50.0, "ethical_cost": 50.0, "failure_risk": 50.0,
                        }
                else:
                    if crit_obj is not None and not isinstance(crit_obj, dict):
                        crit_dict = {
                            "safety": getattr(crit_obj, "safety", 50.0),
                            "information_gain": getattr(crit_obj, "information_gain", 50.0),
                            "resource_preservation": getattr(crit_obj, "resource_preservation", 50.0),
                            "group_cohesion": getattr(crit_obj, "group_cohesion", 50.0),
                            "time_efficiency": getattr(crit_obj, "time_efficiency", 50.0),
                            "threat_exposure": getattr(crit_obj, "threat_exposure", 50.0),
                        }
                    elif isinstance(crit_obj, dict):
                        crit_dict = crit_obj
                    else:
                        crit_dict = {
                            "safety": 50.0, "information_gain": 50.0, "resource_preservation": 50.0,
                            "group_cohesion": 50.0, "time_efficiency": 50.0, "threat_exposure": 50.0,
                        }

                alt_list.append({
                    "id": getattr(ch, "id", ""),
                    "label": getattr(ch, "label", getattr(ch, "id", "")),
                    "criteria": crit_dict,
                })

            # Determine weights
            if custom_weights:
                weights = custom_weights
            elif method == "FINAL_TOPSIS":
                # Final chapter criteria default weights
                weights = {
                    "survival": 0.25,
                    "group_preservation": 0.20,
                    "identity_certainty": 0.20,
                    "system_stability": 0.15,
                    "ethical_cost": 0.10,
                    "failure_risk": 0.10,
                }
            else:
                weights = get_default_ahp_weights()

            # Criteria types
            if method == "FINAL_TOPSIS":
                c_types = {
                    "survival": "BENEFIT",
                    "group_preservation": "BENEFIT",
                    "identity_certainty": "BENEFIT",
                    "system_stability": "BENEFIT",
                    "ethical_cost": "COST",
                    "failure_risk": "COST",
                }
            else:
                c_types = CRITERIA_TYPES

            topsis_res = calculate_topsis(alt_list, weights, c_types)
            best_id = topsis_res["best_alternative_id"]
            best_ch = next((a for a in alt_list if a["id"] == best_id), alt_list[0])

            explanation = generate_topsis_explanation(
                best_ch, weights, c_types, topsis_res["ranking"], state_ctx
            )

            # Showcase moment: Check if scene is Assembly Area and looped_safe_zone evidence is discovered
            ev_codes = []
            if hasattr(session, "evidence"):
                for e in session.evidence:
                    code = getattr(e, "code", None)
                    if not code and hasattr(e, "evidence"):
                        code = getattr(e.evidence, "code", None)
                    if code:
                        ev_codes.append(code)

            if getattr(scene, "id", "") in ["assembly_02", "assembly_03", "assembly_escape"] or "looped_safe_zone" in ev_codes:
                if "looped_safe_zone" in ev_codes:
                    dynamic_notice = (
                        "PREVIOUS RECOMMENDATION INVALIDATED: Yeni keşfedilen mekânsal döngü kanıtı (looped_safe_zone) "
                        "sebebiyle sığınak güvenliği varsayımı çökmüştür. Tehdit modeli güncellenmiş ve acil tahliye seçenekleri önceliklendirilmiştir."
                    )

            return {
                "scene_id": getattr(scene, "id", ""),
                "method": method,
                "model_confidence": model_confidence,
                "recommended_choice_id": best_id,
                "recommended_choice_label": best_ch["label"],
                "ranking": topsis_res["ranking"],
                "explanation": explanation,
                "dynamic_notice": dynamic_notice,
                "details": {
                    "raw_matrix": topsis_res["raw_matrix"],
                    "normalized_matrix": topsis_res["normalized_matrix"],
                    "weighted_matrix": topsis_res["weighted_matrix"],
                    "ideal_best": topsis_res["ideal_best"],
                    "ideal_worst": topsis_res["ideal_worst"],
                    "distances_plus": topsis_res["distances_plus"],
                    "distances_minus": topsis_res["distances_minus"],
                    "closeness": topsis_res["closeness"],
                },
            }

        # 2. HURWICZ
        elif method == "HURWICZ":
            alpha = float(getattr(session, "risk_attitude_alpha", 0.5))
            alt_list = []
            for ch in available_choices:
                raw_p = getattr(ch, "payoff_matrix_json", None)
                if isinstance(raw_p, str):
                    try:
                        p_data = json.loads(raw_p)
                    except Exception:
                        p_data = [50.0]
                elif isinstance(raw_p, (list, dict)):
                    p_data = raw_p
                else:
                    p_data = [60.0, 40.0]

                alt_list.append({
                    "id": getattr(ch, "id", ""),
                    "label": getattr(ch, "label", getattr(ch, "id", "")),
                    "payoffs": p_data,
                })

            hurwicz_res = calculate_hurwicz(alt_list, alpha)
            best_id = hurwicz_res["best_alternative_id"]
            best_ch = next((a for a in hurwicz_res["ranking"] if a["choice_id"] == best_id), hurwicz_res["ranking"][0])

            explanation = generate_hurwicz_explanation(best_ch, alpha, hurwicz_res["ranking"])

            return {
                "scene_id": getattr(scene, "id", ""),
                "method": "HURWICZ",
                "model_confidence": model_confidence,
                "recommended_choice_id": best_id,
                "recommended_choice_label": best_ch["label"],
                "ranking": hurwicz_res["ranking"],
                "explanation": explanation,
                "dynamic_notice": None,
                "details": {
                    "alpha": alpha,
                    "natural_states": ["harmless_render_error", "hostile_residual", "spatial_static_shift"],
                },
            }

        # 3. EXPECTED_VALUE
        elif method == "EXPECTED_VALUE":
            # Extract state probabilities from first choice or scene
            state_probs = {"stable_window": 0.50, "rapid_static_collapse": 0.30, "residual_interference": 0.20}
            first_ch = available_choices[0]
            raw_sp = getattr(first_ch, "state_probabilities_json", None)
            if isinstance(raw_sp, str):
                try:
                    sp_dict = json.loads(raw_sp)
                    if sp_dict:
                        state_probs = sp_dict
                except Exception:
                    pass

            alt_list = []
            for ch in available_choices:
                raw_pm = getattr(ch, "payoff_matrix_json", None)
                if isinstance(raw_pm, str):
                    try:
                        pm_data = json.loads(raw_pm)
                    except Exception:
                        pm_data = {}
                elif isinstance(raw_pm, dict):
                    pm_data = raw_pm
                else:
                    pm_data = {"stable_window": 50.0, "rapid_static_collapse": 40.0, "residual_interference": 45.0}

                alt_list.append({
                    "id": getattr(ch, "id", ""),
                    "label": getattr(ch, "label", getattr(ch, "id", "")),
                    "payoffs": pm_data,
                })

            ev_res = calculate_expected_value(alt_list, state_probs)
            best_id = ev_res["best_alternative_id"]
            best_ch = next((a for a in ev_res["ranking"] if a["choice_id"] == best_id), ev_res["ranking"][0])

            explanation = generate_expected_value_explanation(best_ch, ev_res["state_probabilities"], ev_res["ranking"])

            return {
                "scene_id": getattr(scene, "id", ""),
                "method": "EXPECTED_VALUE",
                "model_confidence": model_confidence,
                "recommended_choice_id": best_id,
                "recommended_choice_label": best_ch["label"],
                "ranking": ev_res["ranking"],
                "explanation": explanation,
                "dynamic_notice": None,
                "details": {
                    "state_probabilities": ev_res["state_probabilities"],
                },
            }

        # Fallback
        return {
            "scene_id": getattr(scene, "id", ""),
            "method": method,
            "model_confidence": model_confidence,
            "recommended_choice_id": getattr(available_choices[0], "id", ""),
            "recommended_choice_label": getattr(available_choices[0], "label", ""),
            "ranking": [],
            "explanation": {"summary": "Karar analizi tamamlandı.", "advantages": [], "disadvantages": [], "criteria_weights": {}},
            "dynamic_notice": None,
            "details": None,
        }
