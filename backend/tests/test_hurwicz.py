import pytest
from app.services.hurwicz import calculate_hurwicz


def test_hurwicz_alpha_extremes():
    alternatives = [
        {"id": "high_variance", "payoffs": [100.0, 10.0]},
        {"id": "stable", "payoffs": [60.0, 50.0]},
    ]

    # Alpha = 1.0 (Maximax / Optimistic): High variance alternative (max=100) must win
    res_opt = calculate_hurwicz(alternatives, alpha=1.0)
    assert res_opt["best_alternative_id"] == "high_variance"
    assert res_opt["ranking"][0]["score"] == 100.0

    # Alpha = 0.0 (Maximin / Pessimistic/Cautious): Stable alternative (min=50 > 10) must win
    res_pess = calculate_hurwicz(alternatives, alpha=0.0)
    assert res_pess["best_alternative_id"] == "stable"
    assert res_pess["ranking"][0]["score"] == 50.0


def test_hurwicz_balanced():
    alternatives = [
        {"id": "alt_a", "payoffs": [80.0, 40.0]},  # 0.5*80 + 0.5*40 = 60
        {"id": "alt_b", "payoffs": [70.0, 30.0]},  # 0.5*70 + 0.5*30 = 50
    ]
    res = calculate_hurwicz(alternatives, alpha=0.5)
    assert res["best_alternative_id"] == "alt_a"
    assert res["ranking"][0]["score"] == 60.0
