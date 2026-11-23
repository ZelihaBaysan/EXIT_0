from datetime import datetime
from sqlalchemy import (
    Column,
    String,
    Integer,
    Float,
    Boolean,
    Text,
    DateTime,
    ForeignKey,
)
from sqlalchemy.orm import relationship
from .database import Base


class Criterion(Base):
    __tablename__ = "criteria"

    id = Column(Integer, primary_key=True, index=True)
    code = Column(String(50), unique=True, nullable=False, index=True)
    name = Column(String(100), nullable=False)
    criterion_type = Column(String(20), nullable=False)  # "BENEFIT" or "COST"
    description = Column(Text, nullable=True)


class Scene(Base):
    __tablename__ = "scenes"

    id = Column(String(64), primary_key=True, index=True)
    chapter = Column(Integer, nullable=False, default=0)
    title = Column(String(150), nullable=False)
    subtitle = Column(String(200), nullable=True)
    narrative = Column(Text, nullable=False)
    speaker = Column(String(50), nullable=True)
    zone = Column(String(100), nullable=False)
    background_key = Column(String(50), nullable=False)  # e.g. "env-yellow-hall"
    scene_type = Column(String(30), nullable=False, default="DECISION")  # DECISION, NARRATIVE, ENDING
    decision_method = Column(String(30), nullable=False, default="TOPSIS")  # TOPSIS, HURWICZ, EXPECTED_VALUE, NARRATIVE, FINAL_TOPSIS
    is_ending = Column(Boolean, default=False)
    order_hint = Column(Integer, default=0)

    choices = relationship("Choice", back_populates="scene", cascade="all, delete-orphan", order_by="Choice.order_index")


class Choice(Base):
    __tablename__ = "choices"

    id = Column(String(64), primary_key=True, index=True)
    scene_id = Column(String(64), ForeignKey("scenes.id"), nullable=False, index=True)
    label = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    next_scene_id = Column(String(64), nullable=True)
    order_index = Column(Integer, default=0)
    conditions_json = Column(Text, nullable=True)  # JSON string
    effects_json = Column(Text, nullable=True)  # JSON string
    outcome_text = Column(Text, nullable=True)
    hidden_until_available = Column(Boolean, default=False)
    payoff_matrix_json = Column(Text, nullable=True)  # JSON for Hurwicz payoffs or EV payoffs
    state_probabilities_json = Column(Text, nullable=True)  # JSON for EV state probabilities

    scene = relationship("Scene", back_populates="choices")
    criteria = relationship("ChoiceCriteria", back_populates="choice", uselist=False, cascade="all, delete-orphan")


class ChoiceCriteria(Base):
    __tablename__ = "choice_criteria"

    id = Column(Integer, primary_key=True, index=True)
    choice_id = Column(String(64), ForeignKey("choices.id"), nullable=False, unique=True, index=True)
    safety = Column(Float, default=50.0)
    information_gain = Column(Float, default=50.0)
    resource_preservation = Column(Float, default=50.0)
    group_cohesion = Column(Float, default=50.0)
    time_efficiency = Column(Float, default=50.0)
    threat_exposure = Column(Float, default=50.0)  # COST criterion

    choice = relationship("Choice", back_populates="criteria")


class Character(Base):
    __tablename__ = "characters"

    id = Column(String(50), primary_key=True, index=True)
    code = Column(String(50), unique=True, nullable=False, index=True)
    name = Column(String(100), nullable=False)
    role = Column(String(100), nullable=True)
    description = Column(Text, nullable=True)


class Item(Base):
    __tablename__ = "items"

    id = Column(String(50), primary_key=True, index=True)
    code = Column(String(50), unique=True, nullable=False, index=True)
    name = Column(String(100), nullable=False)
    description = Column(Text, nullable=True)


class Evidence(Base):
    __tablename__ = "evidence"

    id = Column(String(50), primary_key=True, index=True)
    code = Column(String(50), unique=True, nullable=False, index=True)
    title = Column(String(150), nullable=False)
    description = Column(Text, nullable=True)
    likelihoods_json = Column(Text, nullable=False)  # JSON: P(E|H) for each hypothesis


class GameSession(Base):
    __tablename__ = "game_sessions"

    id = Column(String(64), primary_key=True, index=True)
    player_name = Column(String(100), default="Subject 07")
    current_scene_id = Column(String(64), ForeignKey("scenes.id"), nullable=False)
    health = Column(Float, default=100.0)
    stress = Column(Float, default=8.0)
    energy = Column(Float, default=100.0)
    resources = Column(Float, default=35.0)
    information = Column(Float, default=2.0)
    group_cohesion = Column(Float, default=61.0)
    zone_stability = Column(Float, default=89.0)
    time_remaining_minutes = Column(Integer, default=270)
    risk_attitude_alpha = Column(Float, default=0.5)
    status = Column(String(30), default="ACTIVE")  # ACTIVE, GAME_OVER, COMPLETED
    ending_id = Column(String(64), nullable=True)
    bayes_posterior_json = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    current_scene = relationship("Scene")
    character_states = relationship("CharacterState", back_populates="session", cascade="all, delete-orphan")
    items = relationship("SessionItem", back_populates="session", cascade="all, delete-orphan")
    evidence = relationship("SessionEvidence", back_populates="session", cascade="all, delete-orphan")
    flags = relationship("SessionFlag", back_populates="session", cascade="all, delete-orphan")
    decision_logs = relationship("DecisionLog", back_populates="session", cascade="all, delete-orphan", order_by="DecisionLog.id")


class CharacterState(Base):
    __tablename__ = "character_states"

    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(String(64), ForeignKey("game_sessions.id"), nullable=False, index=True)
    character_id = Column(String(50), ForeignKey("characters.id"), nullable=False)
    alive = Column(Boolean, default=True)
    health = Column(Float, default=100.0)
    stress = Column(Float, default=10.0)
    trust = Column(Float, default=50.0)
    injured = Column(Boolean, default=False)
    separated = Column(Boolean, default=False)
    residual_risk = Column(Float, default=0.0)

    session = relationship("GameSession", back_populates="character_states")
    character = relationship("Character")


class SessionItem(Base):
    __tablename__ = "session_items"

    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(String(64), ForeignKey("game_sessions.id"), nullable=False, index=True)
    item_id = Column(String(50), ForeignKey("items.id"), nullable=False)
    quantity = Column(Integer, default=1)

    session = relationship("GameSession", back_populates="items")
    item = relationship("Item")


class SessionEvidence(Base):
    __tablename__ = "session_evidence"

    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(String(64), ForeignKey("game_sessions.id"), nullable=False, index=True)
    evidence_id = Column(String(50), ForeignKey("evidence.id"), nullable=False)
    discovered_at_scene = Column(String(64), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    session = relationship("GameSession", back_populates="evidence")
    evidence = relationship("Evidence")


class SessionFlag(Base):
    __tablename__ = "session_flags"

    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(String(64), ForeignKey("game_sessions.id"), nullable=False, index=True)
    key = Column(String(100), nullable=False)
    value = Column(String(255), nullable=False)

    session = relationship("GameSession", back_populates="flags")


class DecisionLog(Base):
    __tablename__ = "decision_logs"

    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(String(64), ForeignKey("game_sessions.id"), nullable=False, index=True)
    scene_id = Column(String(64), nullable=False)
    selected_choice_id = Column(String(64), nullable=False)
    recommended_choice_id = Column(String(64), nullable=True)
    method_used = Column(String(50), nullable=False)
    selected_score = Column(Float, nullable=True)
    recommended_score = Column(Float, nullable=True)
    regret = Column(Float, nullable=True)
    ranking_json = Column(Text, nullable=True)  # JSON
    explanation_json = Column(Text, nullable=True)  # JSON
    state_before_json = Column(Text, nullable=False)  # JSON
    state_after_json = Column(Text, nullable=False)  # JSON
    followed_recommendation = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    session = relationship("GameSession", back_populates="decision_logs")
