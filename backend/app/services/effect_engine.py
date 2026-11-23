import json
from typing import Dict, Any, List, Optional


class EffectEngine:
    """
    Applies data-driven choice effects to session state, inventory, evidence, flags, and character states.
    Enforces stat clamping (0-100), time adjustments, and game-over conditions.
    """

    @classmethod
    def apply_effects(
        cls,
        effects: Optional[Dict[str, Any]],
        state: Dict[str, Any],
    ) -> Dict[str, Any]:
        """
        Applies effects dict to state dict.

        Args:
            effects: Dict or JSON string containing 'stats', 'time_minutes', 'items_add',
                     'items_remove', 'evidence_add', 'flags_set', 'characters'
            state: Mutable or immutable dict representing the session state

        Returns:
            Updated state dict with applied changes, clamped values, and game-over evaluation.
        """
        new_state = {
            "health": float(state.get("health", 100.0)),
            "stress": float(state.get("stress", 8.0)),
            "energy": float(state.get("energy", 100.0)),
            "resources": float(state.get("resources", 35.0)),
            "information": float(state.get("information", 2.0)),
            "group_cohesion": float(state.get("group_cohesion", 61.0)),
            "zone_stability": float(state.get("zone_stability", 89.0)),
            "time_remaining_minutes": int(state.get("time_remaining_minutes", 270)),
            "status": state.get("status", "ACTIVE"),
            "items": list(state.get("items", [])),
            "evidence": list(state.get("evidence", [])),
            "flags": dict(state.get("flags", {})),
            "characters": {k: dict(v) for k, v in state.get("characters", {}).items()},
        }

        if not effects:
            return new_state

        if isinstance(effects, str):
            try:
                effects = json.loads(effects)
            except Exception:
                return new_state

        # 1. Apply numeric player stats
        if "stats" in effects:
            for stat_key, delta in effects["stats"].items():
                if stat_key in new_state:
                    new_val = new_state[stat_key] + float(delta)
                    new_state[stat_key] = max(0.0, min(100.0, new_val))

        # 2. Time progression
        if "time_minutes" in effects:
            # negative delta reduces time remaining
            delta_t = int(effects["time_minutes"])
            new_state["time_remaining_minutes"] = max(0, new_state["time_remaining_minutes"] + delta_t)

        # 3. Items added / removed
        if "items_add" in effects:
            for it in effects["items_add"]:
                if it not in new_state["items"]:
                    new_state["items"].append(it)

        if "items_remove" in effects:
            for it in effects["items_remove"]:
                if it in new_state["items"]:
                    new_state["items"].remove(it)

        # 4. Evidence added
        if "evidence_add" in effects:
            for ev in effects["evidence_add"]:
                if ev not in new_state["evidence"]:
                    new_state["evidence"].append(ev)

        # 5. Flags set
        if "flags_set" in effects:
            for fk, fv in effects["flags_set"].items():
                new_state["flags"][fk] = str(fv)

        # 6. Characters updates
        if "characters" in effects:
            for char_code, char_mod in effects["characters"].items():
                if char_code not in new_state["characters"]:
                    new_state["characters"][char_code] = {
                        "alive": True,
                        "health": 100.0,
                        "stress": 10.0,
                        "trust": 50.0,
                        "injured": False,
                        "separated": False,
                        "residual_risk": 0.0,
                    }
                c_data = new_state["characters"][char_code]

                if "alive" in char_mod:
                    c_data["alive"] = bool(char_mod["alive"])
                if "injured" in char_mod:
                    c_data["injured"] = bool(char_mod["injured"])
                if "separated" in char_mod:
                    c_data["separated"] = bool(char_mod["separated"])
                if "health" in char_mod:
                    c_data["health"] = max(0.0, min(100.0, c_data.get("health", 100.0) + float(char_mod["health"])))
                    if c_data["health"] <= 0:
                        c_data["alive"] = False
                if "stress" in char_mod:
                    c_data["stress"] = max(0.0, min(100.0, c_data.get("stress", 10.0) + float(char_mod["stress"])))
                if "trust" in char_mod:
                    c_data["trust"] = max(0.0, min(100.0, c_data.get("trust", 50.0) + float(char_mod["trust"])))
                if "residual_risk" in char_mod:
                    c_data["residual_risk"] = max(0.0, min(100.0, c_data.get("residual_risk", 0.0) + float(char_mod["residual_risk"])))

        # 7. Stress panic check
        if new_state["stress"] >= 100.0:
            # Severe panic event consequence
            new_state["energy"] = max(0.0, new_state["energy"] - 15.0)
            new_state["group_cohesion"] = max(0.0, new_state["group_cohesion"] - 10.0)

        # 8. Game over condition
        if new_state["health"] <= 0.0 or new_state["zone_stability"] <= 0.0:
            new_state["status"] = "GAME_OVER"

        return new_state
