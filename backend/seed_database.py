import json
import os
from pathlib import Path
from sqlalchemy.orm import Session
from app.database import engine, SessionLocal, Base
from app.models import (
    Character,
    Criterion,
    Evidence,
    Item,
    Scene,
    Choice,
    ChoiceCriteria,
)

SEED_DIR = Path(__file__).resolve().parent / "app" / "seed"


def seed_criteria(db: Session):
    file_path = SEED_DIR / "criteria.json"
    if not file_path.exists():
        return
    with open(file_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    for item in data:
        existing = db.query(Criterion).filter(Criterion.code == item["code"]).first()
        if not existing:
            c = Criterion(
                code=item["code"],
                name=item["name"],
                criterion_type=item["criterion_type"],
                description=item.get("description"),
            )
            db.add(c)
    db.commit()


def seed_characters(db: Session):
    file_path = SEED_DIR / "characters.json"
    if not file_path.exists():
        return
    with open(file_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    for item in data:
        existing = db.query(Character).filter(Character.id == item["id"]).first()
        if not existing:
            c = Character(
                id=item["id"],
                code=item["code"],
                name=item["name"],
                role=item.get("role"),
                description=item.get("description"),
            )
            db.add(c)
    db.commit()


def seed_items(db: Session):
    file_path = SEED_DIR / "items.json"
    if not file_path.exists():
        return
    with open(file_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    for item in data:
        existing = db.query(Item).filter(Item.id == item["id"]).first()
        if not existing:
            it = Item(
                id=item["id"],
                code=item["code"],
                name=item["name"],
                description=item.get("description"),
            )
            db.add(it)
    db.commit()


def seed_evidence(db: Session):
    file_path = SEED_DIR / "evidence.json"
    if not file_path.exists():
        return
    with open(file_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    for item in data:
        existing = db.query(Evidence).filter(Evidence.id == item["id"]).first()
        if not existing:
            ev = Evidence(
                id=item["id"],
                code=item["code"],
                title=item["title"],
                description=item.get("description"),
                likelihoods_json=json.dumps(item["likelihoods"]),
            )
            db.add(ev)
    db.commit()


def seed_scenes(db: Session):
    file_path = SEED_DIR / "scenes.json"
    if not file_path.exists():
        return
    with open(file_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    for sc_data in data:
        sc = db.query(Scene).filter(Scene.id == sc_data["id"]).first()
        values = dict(
            chapter=sc_data.get("chapter", 0),
            title=sc_data["title"],
            subtitle=sc_data.get("subtitle"),
            narrative=sc_data["narrative"],
            speaker=sc_data.get("speaker"),
            zone=sc_data.get("zone", "Default Zone"),
            background_key=sc_data.get("background_key", "env-orientation"),
            scene_type=sc_data.get("scene_type", "DECISION"),
            decision_method=sc_data.get("decision_method", "TOPSIS"),
            is_ending=sc_data.get("is_ending", False),
            order_hint=sc_data.get("order_hint", 0),
        )
        if sc is None:
            sc = Scene(id=sc_data["id"], **values)
            db.add(sc)
            db.flush()
        else:
            for key, value in values.items():
                setattr(sc, key, value)

        for ch_data in sc_data.get("choices", []):
            ch = db.query(Choice).filter(Choice.id == ch_data["id"]).first()
            cond_str = json.dumps(ch_data["conditions_json"]) if isinstance(ch_data.get("conditions_json"), (dict, list)) else ch_data.get("conditions_json")
            eff_str = json.dumps(ch_data["effects"]) if isinstance(ch_data.get("effects"), (dict, list)) else ch_data.get("effects_json")
            payoffs_str = ch_data.get("payoff_matrix_json")
            if isinstance(payoffs_str, (dict, list)):
                payoffs_str = json.dumps(payoffs_str)
            probs_str = ch_data.get("state_probabilities_json")
            if isinstance(probs_str, (dict, list)):
                probs_str = json.dumps(probs_str)

            values = dict(
                scene_id=sc.id,
                label=ch_data["label"],
                description=ch_data.get("description"),
                next_scene_id=ch_data.get("next_scene_id"),
                order_index=ch_data.get("order_index", 0),
                conditions_json=cond_str,
                effects_json=eff_str,
                outcome_text=ch_data.get("outcome_text"),
                hidden_until_available=ch_data.get("hidden_until_available", False),
                payoff_matrix_json=payoffs_str,
                state_probabilities_json=probs_str,
            )
            if ch is None:
                ch = Choice(id=ch_data["id"], **values)
                db.add(ch)
                db.flush()
            else:
                for key, value in values.items():
                    setattr(ch, key, value)

            # Choice criteria
            if "criteria" in ch_data and ch_data["criteria"]:
                crit_data = ch_data["criteria"]
                existing_crit = db.query(ChoiceCriteria).filter(ChoiceCriteria.choice_id == ch.id).first()
                if not existing_crit:
                    cc = ChoiceCriteria(
                        choice_id=ch.id,
                        safety=float(crit_data.get("safety", crit_data.get("survival", 50.0))),
                        information_gain=float(crit_data.get("information_gain", crit_data.get("group_preservation", 50.0))),
                        resource_preservation=float(crit_data.get("resource_preservation", crit_data.get("identity_certainty", 50.0))),
                        group_cohesion=float(crit_data.get("group_cohesion", crit_data.get("system_stability", 50.0))),
                        time_efficiency=float(crit_data.get("time_efficiency", crit_data.get("ethical_cost", 50.0))),
                        threat_exposure=float(crit_data.get("threat_exposure", crit_data.get("failure_risk", 50.0))),
                    )
                    db.add(cc)

    db.commit()


def seed_all(db: Session = None):
    close_when_done = False
    if db is None:
        Base.metadata.create_all(bind=engine)
        db = SessionLocal()
        close_when_done = True

    try:
        seed_criteria(db)
        seed_characters(db)
        seed_items(db)
        seed_evidence(db)
        seed_scenes(db)
        print("EXIT_0 database successfully seeded.")
    finally:
        if close_when_done:
            db.close()


if __name__ == "__main__":
    seed_all()
