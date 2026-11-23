from typing import List, Dict, Any


def calculate_hurwicz(
    alternatives: List[Dict[str, Any]],
    alpha: float = 0.5,
) -> Dict[str, Any]:
    """
    Computes Hurwicz Criterion for decision-making under uncertainty.
    
    Formula:
        H_i = alpha * max(payoff_i) + (1 - alpha) * min(payoff_i)

    Args:
        alternatives: List of dicts, each with 'id', 'label', and 'payoffs'
                      (either list of float payoffs or dict of state -> payoff)
        alpha: Coefficient of optimism (0.0 = purely cautious/maximin, 1.0 = purely optimistic/maximax)

    Returns:
        Dict with ranking, best alternative, alpha, and breakdown of min/max/hurwicz values.
    """
    alpha = max(0.0, min(1.0, float(alpha)))
    results = []

    for alt in alternatives:
        alt_id = alt["id"]
        label = alt.get("label", alt_id)
        raw_payoffs = alt.get("payoffs", [])

        if isinstance(raw_payoffs, dict):
            payoff_vals = [float(v) for v in raw_payoffs.values()]
        elif isinstance(raw_payoffs, list):
            payoff_vals = [float(v) for v in raw_payoffs]
        else:
            payoff_vals = [50.0]

        if not payoff_vals:
            payoff_vals = [50.0]

        best_val = max(payoff_vals)
        worst_val = min(payoff_vals)
        h_score = (alpha * best_val) + ((1.0 - alpha) * worst_val)

        results.append({
            "choice_id": alt_id,
            "label": label,
            "score": round(float(h_score), 4),
            "best_payoff": round(float(best_val), 4),
            "worst_payoff": round(float(worst_val), 4),
            "payoffs": payoff_vals,
        })

    # Sort descending by Hurwicz score
    results.sort(key=lambda x: x["score"], reverse=True)

    ranking = []
    for rank_pos, item in enumerate(results):
        ranking.append({
            "choice_id": item["choice_id"],
            "label": item["label"],
            "score": item["score"],
            "rank": rank_pos + 1,
            "best_payoff": item["best_payoff"],
            "worst_payoff": item["worst_payoff"],
        })

    best_alternative_id = ranking[0]["choice_id"] if ranking else ""

    return {
        "ranking": ranking,
        "best_alternative_id": best_alternative_id,
        "alpha": alpha,
        "method": "HURWICZ",
    }
