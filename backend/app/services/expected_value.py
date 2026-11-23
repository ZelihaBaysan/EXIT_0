from typing import List, Dict, Any
import math


def calculate_expected_value(
    alternatives: List[Dict[str, Any]],
    state_probabilities: Dict[str, float],
) -> Dict[str, Any]:
    """
    Computes Expected Value (EV) for decision-making under risk.

    Formula:
        EV_i = sum_j ( P(state_j) * payoff(i, j) )

    Args:
        alternatives: List of alternatives with 'id', 'label', and 'payoff_matrix'
                      e.g. {'id': 'route_a', 'payoffs': {'stable_window': 80, 'rapid_collapse': 20, ...}}
        state_probabilities: Dict mapping state name to probability. Must sum to 1.0.

    Returns:
        Dict with ranking, EV scores, validated probabilities, and payoff breakdown.
    """
    # Validate probabilities sum to 1
    total_prob = sum(state_probabilities.values())
    if not math.isclose(total_prob, 1.0, rel_tol=1e-3, abs_tol=1e-3):
        # Normalize to 1.0 if slightly off
        if total_prob > 0:
            state_probabilities = {k: v / total_prob for k, v in state_probabilities.items()}
        else:
            raise ValueError("State probabilities must be positive and sum to 1.0.")

    results = []

    for alt in alternatives:
        alt_id = alt["id"]
        label = alt.get("label", alt_id)
        payoffs = alt.get("payoffs", {})

        ev = 0.0
        details = {}
        for state, prob in state_probabilities.items():
            payoff = float(payoffs.get(state, 50.0))
            weighted_val = prob * payoff
            ev += weighted_val
            details[state] = {
                "probability": round(prob, 4),
                "payoff": round(payoff, 2),
                "weighted_payoff": round(weighted_val, 4),
            }

        results.append({
            "choice_id": alt_id,
            "label": label,
            "score": round(float(ev), 4),
            "state_breakdown": details,
        })

    # Sort descending by EV score
    results.sort(key=lambda x: x["score"], reverse=True)

    ranking = []
    for rank_pos, item in enumerate(results):
        ranking.append({
            "choice_id": item["choice_id"],
            "label": item["label"],
            "score": item["score"],
            "rank": rank_pos + 1,
            "state_breakdown": item["state_breakdown"],
        })

    best_alternative_id = ranking[0]["choice_id"] if ranking else ""

    return {
        "ranking": ranking,
        "best_alternative_id": best_alternative_id,
        "state_probabilities": {k: round(v, 4) for k, v in state_probabilities.items()},
        "method": "EXPECTED_VALUE",
    }
