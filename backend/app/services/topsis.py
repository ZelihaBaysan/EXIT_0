import numpy as np
from typing import List, Dict, Any, Optional
from ..config import CRITERIA_TYPES


# Mapping between Final chapter criteria and general database criteria
FINAL_CRITERIA_MAPPING = {
    "survival": "safety",
    "group_preservation": "information_gain",
    "identity_certainty": "resource_preservation",
    "system_stability": "group_cohesion",
    "ethical_cost": "time_efficiency",
    "failure_risk": "threat_exposure",
}
REVERSE_FINAL_MAPPING = {v: k for k, v in FINAL_CRITERIA_MAPPING.items()}


def calculate_topsis(
    alternatives: List[Dict[str, Any]],
    weights: Dict[str, float],
    criteria_types: Optional[Dict[str, str]] = None,
) -> Dict[str, Any]:
    """
    Computes TOPSIS (Technique for Order Preference by Similarity to Ideal Solution).

    Args:
        alternatives: List of dicts, each having 'id', 'label', and 'criteria' dict
                      e.g. {'id': 'opt_a', 'label': 'Option A', 'criteria': {'safety': 65, ...}}
        weights: Dict mapping criterion_name to float weight (normalized to sum to 1)
        criteria_types: Dict mapping criterion_name to 'BENEFIT' or 'COST'

    Returns:
        Dict containing:
          - ranking: List of ranked alternatives with scores and rank
          - best_alternative_id: id of highest ranked alternative
          - raw_matrix: 2D array representation
          - normalized_matrix: 2D array representation
          - weighted_matrix: 2D array representation
          - ideal_best: Dict of A+ values
          - ideal_worst: Dict of A- values
          - distances_plus: Dict of S_i+ values
          - distances_minus: Dict of S_i- values
          - closeness: Dict of C_i values
    """
    if not alternatives:
        raise ValueError("Cannot calculate TOPSIS with empty alternatives list.")

    if criteria_types is None:
        criteria_types = CRITERIA_TYPES

    criteria_keys = list(weights.keys())
    m = len(alternatives)
    n = len(criteria_keys)

    # Normalize weights if not summing to 1
    w_sum = sum(weights.values())
    w_vector = np.array([weights[k] / w_sum if w_sum > 0 else 1.0 / n for k in criteria_keys], dtype=float)

    # 1. Build raw decision matrix X (m x n)
    X = np.zeros((m, n), dtype=float)
    for i, alt in enumerate(alternatives):
        crit_dict = alt.get("criteria", {})
        for j, crit_key in enumerate(criteria_keys):
            if crit_key in crit_dict:
                val = crit_dict[crit_key]
            elif crit_key in FINAL_CRITERIA_MAPPING and FINAL_CRITERIA_MAPPING[crit_key] in crit_dict:
                val = crit_dict[FINAL_CRITERIA_MAPPING[crit_key]]
            elif crit_key in REVERSE_FINAL_MAPPING and REVERSE_FINAL_MAPPING[crit_key] in crit_dict:
                val = crit_dict[REVERSE_FINAL_MAPPING[crit_key]]
            else:
                val = 50.0
            X[i, j] = float(val)

    # 2. Vector Normalization: r_ij = x_ij / sqrt(sum_i(x_ij^2))
    norm_factors = np.sqrt(np.sum(X ** 2, axis=0))
    norm_factors[norm_factors == 0] = 1.0  # Avoid division by zero
    R = X / norm_factors

    # 3. Weighted Normalized Matrix: v_ij = w_j * r_ij
    V = R * w_vector

    # 4 & 5. Positive Ideal Solution (A+) and Negative Ideal Solution (A-)
    A_plus = np.zeros(n, dtype=float)
    A_minus = np.zeros(n, dtype=float)

    for j, crit_key in enumerate(criteria_keys):
        c_type = criteria_types.get(crit_key, "BENEFIT").upper()
        if c_type == "BENEFIT":
            A_plus[j] = np.max(V[:, j])
            A_minus[j] = np.min(V[:, j])
        else:  # COST
            A_plus[j] = np.min(V[:, j])
            A_minus[j] = np.max(V[:, j])

    # 6. Euclidean Distances: S_i+ and S_i-
    S_plus = np.sqrt(np.sum((V - A_plus) ** 2, axis=1))
    S_minus = np.sqrt(np.sum((V - A_minus) ** 2, axis=1))

    # 7. Relative Closeness to Ideal: C_i = S_i- / (S_i+ + S_i-)
    denom = S_plus + S_minus
    closeness = np.zeros(m, dtype=float)
    for i in range(m):
        if denom[i] > 0:
            closeness[i] = S_minus[i] / denom[i]
        else:
            closeness[i] = 0.5  # Neutral if distances are identical

    # 8. Rank descending
    sorted_indices = np.argsort(-closeness)

    ranking = []
    for rank_pos, idx in enumerate(sorted_indices):
        ranking.append({
            "choice_id": alternatives[idx]["id"],
            "label": alternatives[idx].get("label", alternatives[idx]["id"]),
            "score": round(float(closeness[idx]), 4),
            "rank": rank_pos + 1,
            "distance_plus": round(float(S_plus[idx]), 4),
            "distance_minus": round(float(S_minus[idx]), 4),
        })

    best_alternative_id = alternatives[sorted_indices[0]]["id"] if m > 0 else ""

    return {
        "ranking": ranking,
        "best_alternative_id": best_alternative_id,
        "criteria_keys": criteria_keys,
        "criteria_types": {k: criteria_types.get(k, "BENEFIT") for k in criteria_keys},
        "raw_matrix": X.tolist(),
        "normalized_matrix": R.tolist(),
        "weighted_matrix": V.tolist(),
        "ideal_best": {k: round(float(A_plus[j]), 4) for j, k in enumerate(criteria_keys)},
        "ideal_worst": {k: round(float(A_minus[j]), 4) for j, k in enumerate(criteria_keys)},
        "distances_plus": {alternatives[i]["id"]: round(float(S_plus[i]), 4) for i in range(m)},
        "distances_minus": {alternatives[i]["id"]: round(float(S_minus[i]), 4) for i in range(m)},
        "closeness": {alternatives[i]["id"]: round(float(closeness[i]), 4) for i in range(m)},
    }
