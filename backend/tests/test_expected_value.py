import pytest
from app.services.expected_value import calculate_expected_value


def test_expected_value_calculation():
    alternatives = [
        {
            "id": "alt_1",
            "payoffs": {"state_a": 100.0, "state_b": 0.0},
        },
        {
            "id": "alt_2",
            "payoffs": {"state_a": 50.0, "state_b": 50.0},
        },
    ]
    # State probabilities: P(A)=0.7, P(B)=0.3
    # EV(1) = 0.7*100 + 0.3*0 = 70.0
    # EV(2) = 0.7*50 + 0.3*50 = 50.0
    state_probs = {"state_a": 0.7, "state_b": 0.3}

    res = calculate_expected_value(alternatives, state_probs)
    assert res["best_alternative_id"] == "alt_1"
    assert res["ranking"][0]["score"] == 70.0
    assert res["ranking"][1]["score"] == 50.0


def test_expected_value_probability_validation():
    alternatives = [{"id": "alt_1", "payoffs": {"s1": 50.0}}]
    # Invalid zero probability
    with pytest.raises(ValueError):
        calculate_expected_value(alternatives, {"s1": 0.0})
