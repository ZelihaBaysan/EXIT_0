from typing import Dict, List, Any
from .topsis import calculate_topsis
from ..config import CRITERIA_TYPES


def calculate_sensitivity(
    alternatives: List[Dict[str, Any]],
    original_weights: Dict[str, float],
    modified_weights: Dict[str, float],
    criteria_types: Dict[str, str] = None,
) -> Dict[str, Any]:
    """
    Computes sensitivity analysis by comparing TOPSIS results under original vs modified criterion weights.

    Args:
        alternatives: List of choice dicts with criteria
        original_weights: Default normalized weights
        modified_weights: User-perturbed weights (will be normalized to 1.0)
        criteria_types: Mapping of criteria to BENEFIT / COST

    Returns:
        Dict with original_ranking, modified_ranking, recommendation_changed, and explanation.
    """
    if criteria_types is None:
        criteria_types = CRITERIA_TYPES

    # Run TOPSIS with original weights
    orig_res = calculate_topsis(alternatives, original_weights, criteria_types)

    # Normalize modified weights
    total_w = sum(modified_weights.values())
    if total_w <= 0:
        n = len(modified_weights)
        norm_mod_weights = {k: 1.0 / n for k in modified_weights}
    else:
        norm_mod_weights = {k: v / total_w for k, v in modified_weights.items()}

    # Run TOPSIS with modified weights
    mod_res = calculate_topsis(alternatives, norm_mod_weights, criteria_types)

    orig_best_id = orig_res["best_alternative_id"]
    mod_best_id = mod_res["best_alternative_id"]
    changed = orig_best_id != mod_best_id

    orig_best_label = next((r["label"] for r in orig_res["ranking"] if r["choice_id"] == orig_best_id), orig_best_id)
    mod_best_label = next((r["label"] for r in mod_res["ranking"] if r["choice_id"] == mod_best_id), mod_best_id)

    if changed:
        explanation = (
            f"Kriter ağırlıklarındaki değişim karar sonucunu doğrudan etkilemiştir. "
            f"Orijinal öneri '{orig_best_label}' iken, yeni ağırlık seti altında 1. sıraya '{mod_best_label}' geçmiştir."
        )
    else:
        explanation = (
            f"Model bu parametre aralığında kararlıdır (robust). "
            f"Kriter ağırlıkları değiştirilmesine rağmen '{orig_best_label}' en yüksek yakınlık katsayısı ile 1. sıradaki yerini korumuştur."
        )

    return {
        "original_ranking": orig_res["ranking"],
        "modified_ranking": mod_res["ranking"],
        "original_recommendation": orig_best_label,
        "new_recommendation": mod_best_label,
        "recommendation_changed": changed,
        "normalized_modified_weights": {k: round(v, 4) for k, v in norm_mod_weights.items()},
        "explanation": explanation,
    }
