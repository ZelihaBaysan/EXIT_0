from typing import Dict, List, Optional
from ..config import INITIAL_BAYES_PRIORS


def update_bayes_posterior(
    prior: Dict[str, float],
    likelihoods: Dict[str, float],
) -> Dict[str, float]:
    """
    Updates prior threat probabilities with evidence likelihoods using Bayes' Theorem:
    
        P(H_i | E) = [ P(E | H_i) * P(H_i) ] / sum_k [ P(E | H_k) * P(H_k) ]

    Args:
        prior: Dict mapping hypothesis name to prior probability
        likelihoods: Dict mapping hypothesis name to likelihood P(E|H_i)

    Returns:
        Dict mapping hypothesis name to normalized posterior probability
    """
    unnormalized = {}
    for h, prior_p in prior.items():
        lik = likelihoods.get(h, 0.5)  # default uninformative 0.5
        unnormalized[h] = prior_p * lik

    total_prob = sum(unnormalized.values())
    if total_prob == 0:
        n = len(prior)
        return {h: round(1.0 / n, 4) for h in prior.keys()}

    posterior = {h: round(p / total_prob, 4) for h, p in unnormalized.items()}

    # Minor adjustment to ensure exact sum of 1.0
    post_sum = sum(posterior.values())
    if post_sum > 0:
        first_key = next(iter(posterior))
        posterior[first_key] = round(posterior[first_key] + (1.0 - post_sum), 4)

    return posterior


def compute_posterior_from_evidence_list(
    evidence_likelihoods_list: List[Dict[str, float]],
    initial_priors: Optional[Dict[str, float]] = None,
) -> Dict[str, float]:
    """
    Sequentially computes Bayesian posterior from a list of discovered evidence likelihoods.
    """
    current = dict(initial_priors if initial_priors is not None else INITIAL_BAYES_PRIORS)
    for lik in evidence_likelihoods_list:
        current = update_bayes_posterior(current, lik)
    return current
