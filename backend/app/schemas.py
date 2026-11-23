
from typing import List, Dict, Optional, Any
from pydantic import BaseModel, Field
from datetime import datetime


class ChoiceCriteriaSchema(BaseModel):
    safety: float = 50.0
    information_gain: float = 50.0
    resource_preservation: float = 50.0
    group_cohesion: float = 50.0
    time_efficiency: float = 50.0
    threat_exposure: float = 50.0


class ChoiceSchema(BaseModel):
    id: str
    scene_id: str
    label: str
    description: Optional[str] = None
    next_scene_id: Optional[str] = None
    order_index: int = 0
    criteria: Optional[ChoiceCriteriaSchema] = None
    is_available: bool = True
    lock_reason: Optional[str] = None
    payoff_matrix: Optional[Dict[str, float]] = None
    state_probabilities: Optional[Dict[str, float]] = None


class SceneResponse(BaseModel):
    id: str
    chapter: int
    title: str
    subtitle: Optional[str] = None
    narrative: str
    speaker: Optional[str] = None
    zone: str
    background_key: str
    scene_type: str
    decision_method: str
    is_ending: bool
    choices: List[ChoiceSchema] = []


class SessionCreateRequest(BaseModel):
    player_name: str = "Subject 07"
    risk_attitude_alpha: float = Field(
        default=0.5,
        ge=0.0,
        le=1.0
    )


class CharacterStateSchema(BaseModel):
    character_id: str
    code: str
    name: str
    role: Optional[str] = None
    alive: bool
    health: float
    stress: float
    trust: float
    injured: bool
    separated: bool
    residual_risk: float


class ItemSchema(BaseModel):
    code: str
    name: str
    description: Optional[str] = None
    quantity: int = 1


class EvidenceSchema(BaseModel):
    code: str
    title: str
    description: Optional[str] = None
    discovered_at_scene: Optional[str] = None


class SessionStateResponse(BaseModel):
    id: str
    player_name: str
    current_scene_id: str
    health: float
    stress: float
    energy: float
    resources: float
    information: float
    group_cohesion: float
    zone_stability: float
    time_remaining_minutes: int
    risk_attitude_alpha: float
    status: str
    ending_id: Optional[str] = None
    bayes_posterior: Dict[str, float] = {}
    characters: List[CharacterStateSchema] = []
    items: List[ItemSchema] = []
    evidence: List[EvidenceSchema] = []
    flags: Dict[str, str] = {}


class DecisionRequest(BaseModel):
    choice_id: str


class DecisionRankItem(BaseModel):
    choice_id: str
    label: str
    score: float
    rank: int


class DecisionExplanation(BaseModel):
    summary: str
    advantages: List[str] = []
    disadvantages: List[str] = []
    criteria_weights: Dict[str, float] = {}


class AnalysisResponse(BaseModel):
    scene_id: str
    method: str
    model_confidence: float
    recommended_choice_id: str
    recommended_choice_label: str
    ranking: List[DecisionRankItem] = []
    explanation: DecisionExplanation
    dynamic_notice: Optional[str] = None
    details: Optional[Dict[str, Any]] = None


class DecisionResponse(BaseModel):
    success: bool
    choice_outcome: Optional[str] = None
    session_state: SessionStateResponse
    next_scene: SceneResponse
    followed_recommendation: bool = False
    regret: Optional[float] = None


class DecisionLogSchema(BaseModel):
    id: int
    session_id: str
    scene_id: str
    selected_choice_id: str
    recommended_choice_id: Optional[str] = None
    method_used: str
    selected_score: Optional[float] = None
    recommended_score: Optional[float] = None
    regret: Optional[float] = None
    followed_recommendation: bool
    ranking: Optional[List[Dict[str, Any]]] = None
    explanation: Optional[Dict[str, Any]] = None
    state_before: Dict[str, Any]
    state_after: Dict[str, Any]
    created_at: datetime


class WhatIfRequest(BaseModel):
    decision_log_id: int
    alternate_choice_id: str


class WhatIfResponse(BaseModel):
    decision_log_id: int
    scene_id: str
    actual_choice_id: str
    actual_choice_label: str
    actual_score: Optional[float] = None
    actual_state_after: Dict[str, Any]
    counterfactual_choice_id: str
    counterfactual_choice_label: str
    counterfactual_score: Optional[float] = None
    counterfactual_state_after: Dict[str, Any]
    hypothetical_next_scene_id: Optional[str] = None
    stat_differences: Dict[str, float] = {}
    analysis_comparison: str


class SensitivityRequest(BaseModel):
    scene_id: str
    criterion_weights: Dict[str, float]


class SensitivityResponse(BaseModel):
    scene_id: str
    original_ranking: List[DecisionRankItem]
    modified_ranking: List[DecisionRankItem]
    original_recommendation: str
    new_recommendation: str
    recommendation_changed: bool
    explanation: str


class AHPRequest(BaseModel):
    matrix: List[List[float]]


class AHPResponse(BaseModel):
    matrix: List[List[float]]
    weights: Dict[str, float]
    lambda_max: float
    ci: float
    cr: float
    is_consistent: bool
    warning: Optional[str] = None


class FinalReportResponse(BaseModel):
    session_id: str
    player_name: str
    status: str

    ending_id: Optional[str] = None
    ending_title: Optional[str] = None
    ending_description: Optional[str] = None

    total_decisions: int
    recommendations_followed: int
    recommendations_rejected: int
    dss_adherence_percentage: float

    average_regret: float
    highest_regret_decision: Optional[Dict[str, Any]] = None

    # Character survival statistics
    surviving_characters_count: int
    separated_characters_count: int = 0
    total_characters_count: int

    # Detailed ending outcomes
    # Will contain evacuation, consciousness,
    # simulation retention and loss information.
    final_outcome: Optional[Dict[str, Any]] = None

    evidence_collected_count: int

    final_stats: Dict[str, float]
    method_usage_counts: Dict[str, int]
    bayes_final_posterior: Dict[str, float]

    decision_timeline: List[Dict[str, Any]] = []

    academic_disclaimer: str
