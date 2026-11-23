import pytest
from app.services.ahp import calculate_ahp, get_default_ahp_weights
from app.config import DEFAULT_AHP_MATRIX, CRITERIA_CODES


def test_default_ahp_consistency():
    res = calculate_ahp(DEFAULT_AHP_MATRIX, CRITERIA_CODES)
    assert res["is_consistent"] is True
    assert res["cr"] < 0.10, f"Expected CR < 0.10, got {res['cr']}"
    assert pytest.approx(sum(res["weights"].values()), rel=1e-3) == 1.0


def test_ahp_weights_ranking():
    weights = get_default_ahp_weights()
    # Safety should be highest priority weight (~0.314)
    assert weights["safety"] > weights["time_efficiency"]
    assert weights["safety"] > weights["resource_preservation"]
    assert pytest.approx(weights["safety"], abs=0.05) == 0.314


def test_ahp_single_criterion():
    res = calculate_ahp([[1.0]], ["single"])
    assert res["weights"]["single"] == 1.0
    assert res["cr"] == 0.0
    assert res["is_consistent"] is True


def test_ahp_inconsistent_matrix():
    # Intentionally inconsistent judgments
    bad_matrix = [
        [1.0, 9.0, 1.0 / 9.0],
        [1.0 / 9.0, 1.0, 9.0],
        [9.0, 1.0 / 9.0, 1.0],
    ]
    res = calculate_ahp(bad_matrix, ["A", "B", "C"])
    assert res["cr"] > 0.10
    assert res["is_consistent"] is False
    assert res["warning"] is not None
