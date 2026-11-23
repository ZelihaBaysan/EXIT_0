import pytest
from app.services.condition_engine import ConditionEvaluator


def test_stat_and_item_conditions():
    ctx = {
        "stats": {"information": 65, "stress": 30},
        "items": ["flashlight", "first_aid_kit"],
        "evidence": ["conflicting_map"],
        "flags": {"school_explored": "true"},
        "characters": {"aras": {"alive": True, "injured": False, "trust": 60}},
    }

    # Case 1: All satisfied
    cond1 = {
        "all": [
            {"stat_min": {"information": 60}},
            {"item_has": "flashlight"},
            {"evidence_has": "conflicting_map"},
        ]
    }
    sat1, reason1 = ConditionEvaluator.evaluate(cond1, ctx)
    assert sat1 is True
    assert reason1 is None

    # Case 2: Missing item
    cond2 = {"item_has": "admin_card"}
    sat2, reason2 = ConditionEvaluator.evaluate(cond2, ctx)
    assert sat2 is False
    assert "admin_card" in reason2

    # Case 3: Insufficient stat
    cond3 = {"stat_min": {"information": 80}}
    sat3, reason3 = ConditionEvaluator.evaluate(cond3, ctx)
    assert sat3 is False
    assert "Yetersiz" in reason3


def test_logical_operators():
    ctx = {
        "stats": {"health": 90},
        "items": ["radio"],
        "evidence": [],
        "flags": {},
        "characters": {},
    }

    # 'any' satisfied if one is true
    cond_any = {
        "any": [
            {"item_has": "flashlight"},  # False
            {"item_has": "radio"},       # True
        ]
    }
    sat_any, _ = ConditionEvaluator.evaluate(cond_any, ctx)
    assert sat_any is True

    # 'not' inverts truth
    cond_not = {"not": {"item_has": "radio"}}
    sat_not, _ = ConditionEvaluator.evaluate(cond_not, ctx)
    assert sat_not is False
