import pytest
from app.services.topsis import calculate_topsis


def test_topsis_closeness_bounds_and_ranking():
    alternatives = [
        {
            "id": "alt_1",
            "label": "Option 1 (High Safety, Low Threat)",
            "criteria": {"safety": 90, "threat_exposure": 10},
        },
        {
            "id": "alt_2",
            "label": "Option 2 (Low Safety, High Threat)",
            "criteria": {"safety": 20, "threat_exposure": 90},
        },
    ]
    weights = {"safety": 0.6, "threat_exposure": 0.4}
    criteria_types = {"safety": "BENEFIT", "threat_exposure": "COST"}

    res = calculate_topsis(alternatives, weights, criteria_types)

    # Verify bounds
    for item in res["ranking"]:
        assert 0.0 <= item["score"] <= 1.0

    # Alt 1 has superior benefit and lower cost, so it must rank 1st
    assert res["best_alternative_id"] == "alt_1"
    assert res["ranking"][0]["choice_id"] == "alt_1"
    assert res["ranking"][0]["score"] > res["ranking"][1]["score"]


def test_topsis_cost_criterion_penalization():
    # Two options with equal benefit, but option A has much higher threat (cost)
    alternatives = [
        {"id": "safe_alt", "criteria": {"safety": 80, "threat_exposure": 20}},
        {"id": "risky_alt", "criteria": {"safety": 80, "threat_exposure": 95}},
    ]
    weights = {"safety": 0.5, "threat_exposure": 0.5}
    criteria_types = {"safety": "BENEFIT", "threat_exposure": "COST"}

    res = calculate_topsis(alternatives, weights, criteria_types)
    assert res["best_alternative_id"] == "safe_alt"
    assert res["ranking"][0]["choice_id"] == "safe_alt"
