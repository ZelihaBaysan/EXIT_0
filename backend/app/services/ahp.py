import numpy as np
from typing import List, Dict, Tuple, Optional
from ..config import DEFAULT_AHP_MATRIX, CRITERIA_CODES, SAATY_RI


def calculate_ahp(
    matrix: List[List[float]],
    criteria_codes: Optional[List[str]] = None,
) -> Dict:
    """
    Computes criterion weights and consistency metrics using the principal eigenvector
    approach of the Analytic Hierarchy Process (AHP - Saaty, 1980).

    Args:
        matrix: Square reciprocal comparison matrix (n x n)
        criteria_codes: Optional list of criterion names/codes

    Returns:
        Dictionary with:
          - weights: Dict[str, float] normalized weights
          - lambda_max: float principal eigenvalue
          - ci: float consistency index
          - cr: float consistency ratio
          - is_consistent: bool (CR < 0.10)
          - warning: Optional[str]
    """
    A = np.array(matrix, dtype=float)
    n = A.shape[0]

    if A.shape[0] != A.shape[1]:
        raise ValueError("AHP matrix must be square.")
    if n < 1:
        raise ValueError("AHP matrix must have at least dimension 1.")

    if criteria_codes is None or len(criteria_codes) != n:
        criteria_codes = CRITERIA_CODES[:n] if len(CRITERIA_CODES) >= n else [f"C{i+1}" for i in range(n)]

    if n == 1:
        return {
            "weights": {criteria_codes[0]: 1.0},
            "lambda_max": 1.0,
            "ci": 0.0,
            "cr": 0.0,
            "is_consistent": True,
            "warning": None,
        }

    # Eigen decomposition
    eigenvalues, eigenvectors = np.linalg.eig(A)

    # Find the maximum real eigenvalue and its corresponding eigenvector
    real_parts = np.real(eigenvalues)
    max_idx = np.argmax(real_parts)
    lambda_max = float(real_parts[max_idx])

    # Corresponding principal eigenvector
    principal_vector = np.real(eigenvectors[:, max_idx])

    # Normalize weights so that all are positive and sum to 1.0
    principal_vector = np.abs(principal_vector)
    weight_sum = np.sum(principal_vector)
    if weight_sum == 0:
        weights_array = np.ones(n) / n
    else:
        weights_array = principal_vector / weight_sum

    # Consistency Index (CI)
    ci = (lambda_max - n) / (n - 1) if n > 1 else 0.0
    ci = max(0.0, float(ci))  # Prevent numerical precision negatives (e.g. -1e-15)

    # Random Index (RI)
    ri = SAATY_RI.get(n, 1.49)

    # Consistency Ratio (CR)
    cr = float(ci / ri) if ri > 0 else 0.0
    is_consistent = cr <= 0.10

    warning = None
    if not is_consistent:
        warning = f"Pairwise comparisons are inconsistent (CR = {cr:.4f} > 0.10). Re-evaluate relative judgments."

    weights_dict = {
        code: round(float(w), 4) for code, w in zip(criteria_codes, weights_array)
    }

    # Ensure weights sum exactly to 1.0 after rounding adjustments
    total_w = sum(weights_dict.values())
    if total_w > 0:
        weights_dict = {k: round(v / total_w, 4) for k, v in weights_dict.items()}

    return {
        "matrix": matrix,
        "weights": weights_dict,
        "lambda_max": round(lambda_max, 4),
        "ci": round(ci, 4),
        "cr": round(cr, 4),
        "is_consistent": is_consistent,
        "warning": warning,
    }


def get_default_ahp_weights() -> Dict[str, float]:
    """Returns the default global criteria weights calculated from expert matrix."""
    result = calculate_ahp(DEFAULT_AHP_MATRIX, CRITERIA_CODES)
    return result["weights"]
