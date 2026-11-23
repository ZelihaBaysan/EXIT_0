import os
from pathlib import Path
from pydantic import BaseModel

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "exit0.db"
DATABASE_URL = os.getenv("DATABASE_URL", f"sqlite:///{DB_PATH}")

PROJECT_TITLE = "EXIT_0"
ACADEMIC_SUBTITLE = "EXIT_0 — A Gamified Multi-Criteria Decision Support System for Survival Decisions Under Risk and Uncertainty"

# 6 Criteria for DSS
CRITERIA_CODES = [
    "safety",
    "information_gain",
    "resource_preservation",
    "group_cohesion",
    "time_efficiency",
    "threat_exposure",
]

CRITERIA_TYPES = {
    "safety": "BENEFIT",
    "information_gain": "BENEFIT",
    "resource_preservation": "BENEFIT",
    "group_cohesion": "BENEFIT",
    "time_efficiency": "BENEFIT",
    "threat_exposure": "COST",
}

# Saaty's Random Index (RI) table for consistency check
SAATY_RI = {
    1: 0.00,
    2: 0.00,
    3: 0.58,
    4: 0.90,
    5: 1.12,
    6: 1.24,
    7: 1.32,
    8: 1.41,
    9: 1.45,
    10: 1.49,
}

# Default expert pairwise comparison matrix for n=6
DEFAULT_AHP_MATRIX = [
    [1.0, 2.0, 3.0, 2.0, 4.0, 2.0],
    [1.0 / 2.0, 1.0, 2.0, 1.0, 3.0, 1.0],
    [1.0 / 3.0, 1.0 / 2.0, 1.0, 1.0 / 2.0, 2.0, 1.0 / 2.0],
    [1.0 / 2.0, 1.0, 2.0, 1.0, 2.0, 1.0 / 2.0],
    [1.0 / 4.0, 1.0 / 3.0, 1.0 / 2.0, 1.0 / 2.0, 1.0, 1.0 / 3.0],
    [1.0 / 2.0, 1.0, 2.0, 2.0, 3.0, 1.0],
]

# Initial Bayesian threat hypothesis priors
INITIAL_BAYES_PRIORS = {
    "environmental_corruption": 0.35,
    "residual_entity": 0.25,
    "false_safe_zone": 0.20,
    "participant_action": 0.10,
    "instruction_system_error": 0.10,
}

# Initial Player State
INITIAL_PLAYER_STATE = {
    "health": 100,
    "stress": 8,
    "energy": 100,
    "resources": 35,
    "information": 2,
    "group_cohesion": 61,
    "zone_stability": 89,
    "time_remaining_minutes": 270,  # 04:30:00
}
