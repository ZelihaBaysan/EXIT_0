import pytest
from app.services.bayes import update_bayes_posterior
from app.config import INITIAL_BAYES_PRIORS


def test_bayes_posterior_sums_to_one():
    likelihoods = {
        "environmental_corruption": 0.5,
        "residual_entity": 0.1,
        "false_safe_zone": 0.3,
        "participant_action": 0.05,
        "instruction_system_error": 0.8,
    }
    posterior = update_bayes_posterior(INITIAL_BAYES_PRIORS, likelihoods)
    assert pytest.approx(sum(posterior.values()), abs=1e-3) == 1.0


def test_bayes_duplicate_on_cctv_updates_residual():
    # Duplicate on CCTV strongly favors residual_entity (likelihood 0.85)
    cctv_likelihoods = {
        "environmental_corruption": 0.20,
        "residual_entity": 0.85,
        "false_safe_zone": 0.10,
        "participant_action": 0.05,
        "instruction_system_error": 0.15,
    }
    posterior = update_bayes_posterior(INITIAL_BAYES_PRIORS, cctv_likelihoods)

    # Prior of residual_entity was 0.25; posterior must increase significantly
    assert posterior["residual_entity"] > INITIAL_BAYES_PRIORS["residual_entity"]
    assert posterior["residual_entity"] > 0.40
