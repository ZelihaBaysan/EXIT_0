from typing import Dict, List, Any


def compute_model_confidence(information: float, evidence_count: int) -> float:
    """
    Transparent synthetic confidence heuristic:
        base = 0.35
        information_component = information / 200
        evidence_component = min(number_of_evidence * 0.04, 0.20)
        confidence = clamp(base + information_component + evidence_component, 0.35, 0.95)
    """
    base = 0.35
    info_comp = float(information) / 200.0
    evid_comp = min(float(evidence_count) * 0.04, 0.20)
    conf = base + info_comp + evid_comp
    return round(max(0.35, min(0.95, conf)), 2)


def generate_topsis_explanation(
    best_choice: Dict[str, Any],
    weights: Dict[str, float],
    criteria_types: Dict[str, str],
    ranking: List[Dict[str, Any]],
    state: Dict[str, Any],
) -> Dict[str, Any]:
    """
    Generates deterministic, explainable rationale for a TOPSIS recommendation.
    """
    crit = best_choice.get("criteria", {})
    label = best_choice.get("label", best_choice.get("id"))

    advantages = []
    disadvantages = []

    # Criteria labels in Turkish
    tr_names = {
        "safety": "Güvenlik",
        "information_gain": "Bilgi Kazanımı",
        "resource_preservation": "Kaynak Korunumu",
        "group_cohesion": "Grup Bütünlüğü",
        "time_efficiency": "Zaman Verimliliği",
        "threat_exposure": "Tehdit Maruziyeti",
        "survival": "Hayatta Kalma",
        "group_preservation": "Grup Korunumu",
        "identity_certainty": "Kimlik Kesinliği",
        "system_stability": "Sistem Kararlılığı",
        "ethical_cost": "Etik Maliyet",
        "failure_risk": "Başarısızlık Riski",
    }

    # Evaluate strong benefit and cost points dynamically
    for c_code, c_type in criteria_types.items():
        val = crit.get(c_code, 50.0)
        w = weights.get(c_code, 0.15)
        name = tr_names.get(c_code, c_code)
        if c_type == "BENEFIT":
            if val >= 75.0:
                advantages.append(f"Çok yüksek {name.lower()} (Skor: {val:.0f}, Ağırlık: {w:.2f})")
            elif val >= 65.0 and w >= 0.15:
                advantages.append(f"Kritik seviyede {name.lower()} avantajı")
            elif val < 40.0:
                disadvantages.append(f"Düşük {name.lower()} skoru ({val:.0f})")
        else:  # COST criterion
            if val >= 65.0:
                disadvantages.append(f"Belirgin {name.lower()} riski (Skor: {val:.0f})")
            elif val <= 35.0:
                advantages.append(f"Düşük {name.lower()} (Maliyet/Risk: {val:.0f})")

    time_val = crit.get("time_efficiency", 50.0)
    if time_val < 45.0:
        disadvantages.append("İlave simülasyon zamanı maliyeti gerektirir")

    resource_val = crit.get("resource_preservation", 50.0)
    if resource_val < 45.0:
        disadvantages.append("Kaynak harcaması gerektirebilir")

    cohesion_val = crit.get("group_cohesion", 50.0)
    if cohesion_val < 40.0:
        disadvantages.append("Grup içi stres veya ayrışma riski oluşturur")

    if not advantages:
        advantages.append("Mevcut kısıtlar altında dengeli risk-ödül profili sunmaktadır")
    if not disadvantages:
        disadvantages.append("Önemli bir doğrudan operasyonel dezavantaj tespit edilmemiştir")

    # Formulate summary sentence
    top_adv = advantages[0].replace("Çok yüksek ", "").replace("Kritik seviyede ", "")
    summary = f"EDEN, {top_adv} sağlaması ve ideal çözüme en yakın yakınlık indeksini üretmesi sebebiyle '{label}' alternatifini önermektedir."

    return {
        "summary": summary,
        "advantages": advantages[:3],
        "disadvantages": disadvantages[:3],
        "criteria_weights": {tr_names.get(k, k): round(v, 4) for k, v in weights.items()},
    }


def generate_hurwicz_explanation(
    best_choice: Dict[str, Any],
    alpha: float,
    ranking: List[Dict[str, Any]],
) -> Dict[str, Any]:
    """
    Generates explainable rationale for a Hurwicz uncertainty decision.
    """
    label = best_choice.get("label", best_choice.get("id"))
    score = best_choice.get("score", 0.0)
    best_p = best_choice.get("best_payoff", 0.0)
    worst_p = best_choice.get("worst_payoff", 0.0)

    stance = "Dengeli"
    if alpha < 0.4:
        stance = "İhtiyatlı (Kötümser / Maximin ağırlıklı)"
    elif alpha > 0.6:
        stance = "İyimser (Maximax ağırlıklı)"

    summary = (
        f"Belirsizlik altında {stance} yaklaşım (α = {alpha:.2f}) tercih edilmiştir. "
        f"'{label}' seçeneği, en kötü senaryo tabanı ({worst_p:.0f}) ile en iyi senaryo tavanı ({best_p:.0f}) "
        f"arasında en yüksek ağırlıklı Hurwicz indeksini ({score:.2f}) sağlamıştır."
    )

    advantages = [
        f"Seçilen α={alpha:.2f} risk tutumuna göre en yüksek ağırlıklı fayda",
        f"En iyi durum potansiyeli: {best_p:.0f} puan",
    ]
    disadvantages = [
        f"Doğal durum olasılıkları kesin olarak bilinememektedir",
        f"En olumsuz senaryo getirisi: {worst_p:.0f} puan",
    ]

    return {
        "summary": summary,
        "advantages": advantages,
        "disadvantages": disadvantages,
        "criteria_weights": {"İyimserlik Katsayısı (Alpha)": alpha},
    }


def generate_expected_value_explanation(
    best_choice: Dict[str, Any],
    state_probabilities: Dict[str, float],
    ranking: List[Dict[str, Any]],
) -> Dict[str, Any]:
    """
    Generates explainable rationale for an Expected Value risk decision.
    """
    label = best_choice.get("label", best_choice.get("id"))
    score = best_choice.get("score", 0.0)

    summary = (
        f"Tahmini senaryo olasılıkları altında yapılan Beklenen Değer (EV) analizinde, "
        f"'{label}' alternatifi {score:.2f} puan ile en yüksek beklenen faydayı üretmiştir."
    )

    most_likely_state = max(state_probabilities.items(), key=lambda x: x[1])

    advantages = [
        f"En yüksek toplam beklenen matematiksel fayda ({score:.2f})",
        f"En olası durum ({most_likely_state[0]}, %{most_likely_state[1]*100:.0f}) karşısında güçlü getiri",
    ]
    disadvantages = [
        "Nadir de olsa yüksek yıkıcı senaryolara karşı kesin mutlak garanti içermez",
        "Olasılık dağılımları simülasyon varsayımlarına dayanmaktadır",
    ]

    return {
        "summary": summary,
        "advantages": advantages,
        "disadvantages": disadvantages,
        "criteria_weights": {k: round(v, 4) for k, v in state_probabilities.items()},
    }
