from typing import List, Dict, Any, Optional


def calculate_regret(
    selected_score: Optional[float],
    best_score: Optional[float],
) -> float:
    """
    Computes decision regret as:
        regret = max(0.0, best_available_score - selected_score)
    """
    if selected_score is None or best_score is None:
        return 0.0
    return max(0.0, round(float(best_score) - float(selected_score), 4))


def analyze_session_regret(decision_logs: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    Computes session-wide regret statistics:
      - average_regret
      - total_regret
      - highest_regret_decision
      - decisions_ranked_by_regret
    """
    if not decision_logs:
        return {
            "average_regret": 0.0,
            "total_regret": 0.0,
            "highest_regret_decision": None,
            "top_regret_decisions": [],
        }

    regrets = []
    valid_logs = []
    for log in decision_logs:
        r = log.get("regret")
        if r is None:
            r = calculate_regret(log.get("selected_score"), log.get("recommended_score"))
        log_copy = dict(log)
        log_copy["regret"] = r
        valid_logs.append(log_copy)
        regrets.append(r)

    total_regret = sum(regrets)
    avg_regret = total_regret / len(regrets) if regrets else 0.0

    valid_logs.sort(key=lambda x: x["regret"], reverse=True)
    highest = valid_logs[0] if valid_logs else None

    return {
        "average_regret": round(avg_regret, 4),
        "total_regret": round(total_regret, 4),
        "highest_regret_decision": highest,
        "top_regret_decisions": valid_logs[:3],
    }
