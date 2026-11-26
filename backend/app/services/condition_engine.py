import json
from typing import Dict, Any, Tuple, Optional, List


class ConditionEvaluator:
    """
    Evaluates data-driven conditional rules against session state.
    Supports logical operators: all, any, not.
    Supports rules: stat_min, stat_max, item_has, item_not_has, evidence_has, evidence_not_has,
                   flag_equals, character_alive, character_injured, character_trust_min.
    """

    @classmethod
    def evaluate(
        cls,
        conditions: Optional[Dict[str, Any]],
        session_data: Dict[str, Any],
    ) -> Tuple[bool, Optional[str]]:
        """
        Evaluates conditions against session context.

        Args:
            conditions: Parsed dict of condition specifications (or None)
            session_data: Context containing:
                          - stats: Dict[str, float] (health, stress, energy, resources, information, etc.)
                          - items: List[str] of item codes owned
                          - evidence: List[str] of evidence codes collected
                          - flags: Dict[str, str] of flags
                          - characters: Dict[str, Dict[str, Any]] (alive, injured, trust, health)

        Returns:
            Tuple of (is_satisfied: bool, lock_reason: Optional[str])
        """
        if not conditions:
            return True, None

        if isinstance(conditions, str):
            try:
                conditions = json.loads(conditions)
            except Exception:
                return True, None

        return cls._eval_node(conditions, session_data)

    @classmethod
    def _eval_node(cls, node: Dict[str, Any], ctx: Dict[str, Any]) -> Tuple[bool, Optional[str]]:
        if not node:
            return True, None

        # Logical 'all'
        if "all" in node:
            for sub in node["all"]:
                sat, reason = cls._eval_node(sub, ctx)
                if not sat:
                    return False, reason
            return True, None

        # Logical 'any'
        if "any" in node:
            reasons = []
            for sub in node["any"]:
                sat, reason = cls._eval_node(sub, ctx)
                if sat:
                    return True, None
                if reason:
                    reasons.append(reason)
            return False, "; ".join(reasons) if reasons else "Gerekli koşullardan en az biri sağlanmalıdır."

        # Logical 'not'
        if "not" in node:
            sat, _ = cls._eval_node(node["not"], ctx)
            if sat:
                return False, "Bu seçenek mevcut koşullarda geçersizdir."
            return True, None

        # Leaf rules
        stats = ctx.get("stats", {})
        items = ctx.get("items", [])
        evidence = ctx.get("evidence", [])
        flags = ctx.get("flags", {})
        characters = ctx.get("characters", {})

        # 1. stat_min
        if "stat_min" in node:
            for stat_name, min_val in node["stat_min"].items():
                curr = stats.get(stat_name, 0)
                if curr < min_val:
                    return False, f"Yetersiz {stat_name.capitalize()} (Gereken: {min_val}, Mevcut: {curr})"

        # 2. stat_max
        if "stat_max" in node:
            for stat_name, max_val in node["stat_max"].items():
                curr = stats.get(stat_name, 0)
                if curr > max_val:
                    return False, f"Yüksek {stat_name.capitalize()} (En fazla: {max_val}, Mevcut: {curr})"

        # 3. item_has
        if "item_has" in node:
            req_item = node["item_has"]
            if isinstance(req_item, list):
                for it in req_item:
                    if it not in items:
                        return False, f"Eksik envanter eşyası: {it}"
            else:
                if req_item not in items:
                    return False, f"Gerekli eşya bulunamadı: {req_item}"

        # 4. item_not_has
        if "item_not_has" in node:
            prohibited = node["item_not_has"]
            if prohibited in items:
                return False, f"Zaten sahip olunan eşya: {prohibited}"

        # 5. evidence_has
        if "evidence_has" in node:
            req_ev = node["evidence_has"]
            if req_ev not in evidence:
                return False, f"Gerekli kanıt eksik: {req_ev}"

        # 6. evidence_not_has
        if "evidence_not_has" in node:
            prohibited_ev = node["evidence_not_has"]
            if prohibited_ev in evidence:
                return False, f"Bu kanıt zaten doğrulandı: {prohibited_ev}"

        # 7. flag_equals
        if "flag_equals" in node:
            for f_key, f_val in node["flag_equals"].items():
                curr_val = flags.get(f_key)
                if str(curr_val).lower() != str(f_val).lower():
                    return False, f"Gereksinim sağlanamadı ({f_key} != {f_val})"

        # 8. character_alive
        if "character_alive" in node:
            char_code = node["character_alive"]
            char_info = characters.get(char_code, {})
            if not char_info.get("alive", True):
                return False, f"{char_code.capitalize()} hayatta değil."

        if "character_separated" in node:
            code = node["character_separated"]
            if not characters.get(code, {}).get("separated", False):
                return False, f"{code.capitalize()} gruptan ayrı değil."

        # 9. character_injured
        if "character_injured" in node:
            char_code = node["character_injured"]
            char_info = characters.get(char_code, {})
            if not char_info.get("injured", False):
                return False, f"{char_code.capitalize()} yaralı değil."

        # 10. character_trust_min
        if "character_trust_min" in node:
            for char_code, min_trust in node["character_trust_min"].items():
                char_info = characters.get(char_code, {})
                curr_trust = char_info.get("trust", 50.0)
                if curr_trust < min_trust:
                    return False, f"{char_code.capitalize()} güven seviyesi yetersiz (Gereken: {min_trust})"

        return True, None
