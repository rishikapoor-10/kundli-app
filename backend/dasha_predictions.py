"""
Personalized 5–7 Year Predictive Analysis Engine
Integrates:
- Vimshottari Dasha (Mahadasha & Antardasha)
- Shodashvarga Divisional Charts (D1, D2, D7, D9, D10, D12, D30, D60)
- Upagrahas (explicitly Gulika & Maandi where relevant)
- Detected Yogas (incl. Nabhasa Yogas)
Produces crisp, short, chart-specific predictions across 5–7 year blocks for:
a. Marriage analysis (divorce, legal suits & marital disputes)
b. Progeny
c. Male child
d. Job promotion & placement
e. Wealth accumulation
f. Purchase of immovable properties & vehicles
g. Quality of life
h. Legal suits & disputes in general
"""

from typing import Dict, Any, List
from backend.config import RASHIS, RASHI_LORDS

MALEFICS = {"Shani", "Mangala", "Rahu", "Ketu", "Surya"}
BENEFICS = {"Guru", "Shukra", "Budha", "Chandra"}
ODD_SIGNS = {0, 2, 4, 6, 8, 10}  # Mesha, Mithuna, Simha, Tula, Dhanu, Kumbha


def _house_lord(asc_sign_idx: int, h_num: int) -> str:
    return RASHI_LORDS[(asc_sign_idx + h_num - 1) % 12]


def _occupants(planets: Dict[str, Any], h_num: int) -> List[str]:
    return [name for name, p in planets.items() if p.get("d1_house") == h_num]


def _upa_in_houses(upagrahas: Dict[str, Any], target_houses: List[int]) -> List[str]:
    hits = []
    for uname in ["Gulika", "Maandi", "Mrityu", "Kaala", "Arthaprahaara"]:
        u = upagrahas.get(uname)
        if u and u.get("house") in target_houses:
            hits.append(f"{uname}(H{u['house']})")
    return hits


def _lord_tag(planets: Dict[str, Any], lord: str) -> str:
    p = planets.get(lord, {})
    dig = p.get("dignity", "")
    dig_short = " [Exalted]" if "Exalted" in dig else " [Debilitated]" if "Debilitated" in dig else " [Own]" if "Own" in dig else ""
    ret = " [R]" if p.get("is_retrograde") else ""
    return f"{lord} in H{p.get('d1_house', '?')}{dig_short}{ret}"


def generate_dasha_predictions(
    planets: Dict[str, Any],
    asc_sign_idx: int,
    divisional_charts: Dict[str, Any],
    upagrahas: Dict[str, Any],
    dasha_data: Dict[str, Any],
    yogas: List[Dict[str, str]],
) -> List[Dict[str, Any]]:
    """
    Generate crisp, personalized predictions for each 5–7 year Vimshottari Dasha block,
    covering all 8 requested life areas.
    """
    blocks = dasha_data.get("predictive_blocks", [])
    d2 = divisional_charts.get("D2", {}).get("placements", {})
    d7 = divisional_charts.get("D7", {}).get("placements", {})
    d9 = divisional_charts.get("D9", {}).get("placements", {})
    d10 = divisional_charts.get("D10", {}).get("placements", {})
    d12 = divisional_charts.get("D12", {}).get("placements", {})
    d30 = divisional_charts.get("D30", {}).get("placements", {})

    # Pre-compute house lords
    l1 = _house_lord(asc_sign_idx, 1)
    l2 = _house_lord(asc_sign_idx, 2)
    l4 = _house_lord(asc_sign_idx, 4)
    l5 = _house_lord(asc_sign_idx, 5)
    l6 = _house_lord(asc_sign_idx, 6)
    l7 = _house_lord(asc_sign_idx, 7)
    l8 = _house_lord(asc_sign_idx, 8)
    l9 = _house_lord(asc_sign_idx, 9)
    l10 = _house_lord(asc_sign_idx, 10)
    l11 = _house_lord(asc_sign_idx, 11)
    l12 = _house_lord(asc_sign_idx, 12)

    occ4 = _occupants(planets, 4)
    occ5 = _occupants(planets, 5)
    occ6 = _occupants(planets, 6)
    occ7 = _occupants(planets, 7)
    occ8 = _occupants(planets, 8)
    occ10 = _occupants(planets, 10)
    occ11 = _occupants(planets, 11)

    has_kuja = any("Kuja" in y["name"] for y in yogas)
    has_hamsa = any("Hamsa" in y["name"] for y in yogas)
    has_dhana = any("Dhana" in y["category"] for y in yogas)

    results: List[Dict[str, Any]] = []

    for block in blocks:
        active = set(block.get("active_lords", []))
        seq_str = " → ".join(block.get("dasha_sequence", [])[:4])
        label = block["label"]

        # Helper to flag if a house lord is activated in this 5-7 yr block
        def act_tag(lords: List[str]) -> str:
            hits = [l for l in lords if l in active]
            return f"Dasha activates {', '.join(hits)}" if hits else f"Indirect dasha focus ({', '.join(list(active)[:2])})"

        # a. Marriage (divorce, legal suits & disputes relating to marriage)
        m_upa = _upa_in_houses(upagrahas, [7, 8, 6, 12])
        m_d9_l7 = d9.get(l7, {})
        m_d9_ve = d9.get("Shukra", {})
        m_risk = []
        if has_kuja:
            m_risk.append("Kuja Dosha")
        if any(p in MALEFICS for p in occ7 + occ8):
            m_risk.append(f"malefics in H7/H8 ({', '.join([p for p in occ7+occ8 if p in MALEFICS])})")
        if m_upa:
            m_risk.append(f"Upagraha pressure ({', '.join(m_upa)})")
        if planets.get(l7, {}).get("d1_house") in {6, 8, 12}:
            m_risk.append(f"7L {l7} in dusthana H{planets[l7]['d1_house']}")
        m_tone = "Elevated dispute/litigation sensitivity" if (len(m_risk) >= 2 and bool(active & {l6, l7, l8, "Mangala", "Shani", "Rahu"})) else ("Moderate friction — manage communication" if m_risk else "Stable marital period")
        marriage_txt = (
            f"{m_tone}. D1: 7L {_lord_tag(planets, l7)}, H7={occ7 or 'empty'}. "
            f"D9: 7L in {m_d9_l7.get('sign_name','?')} (H{m_d9_l7.get('house','?')}), Shukra H{m_d9_ve.get('house','?')}. "
            f"{'Risk factors: ' + '; '.join(m_risk) + '. ' if m_risk else ''}{act_tag([l7, 'Shukra', 'Guru'])}."
        )

        # b. Progeny
        p_upa = _upa_in_houses(upagrahas, [5, 9])
        p_d7_l5 = d7.get(l5, {})
        p_d7_ju = d7.get("Guru", {})
        progeny_txt = (
            f"D1: 5L {_lord_tag(planets, l5)}, H5={occ5 or 'empty'}, Guru H{planets['Guru']['d1_house']}. "
            f"D7: 5L in {p_d7_l5.get('sign_name','?')} (H{p_d7_l5.get('house','?')}), Guru H{p_d7_ju.get('house','?')}. "
            f"{'Upagraha note: ' + ', '.join(p_upa) + '. ' if p_upa else ''}"
            f"{act_tag([l5, 'Guru', l9])}."
        )

        # c. Male child (traditional Vedic indicators: odd sign 5L/Guru/D7)
        odd_hits = []
        if planets.get(l5, {}).get("rashi_index") in ODD_SIGNS:
            odd_hits.append(f"5L {l5} in odd sign")
        if planets.get("Guru", {}).get("rashi_index") in ODD_SIGNS:
            odd_hits.append("Guru in odd sign")
        if d7.get(l5, {}).get("sign_index") in ODD_SIGNS:
            odd_hits.append(f"D7 5L in odd sign")
        male_ind = "Supportive traditional indicators" if len(odd_hits) >= 2 else ("Mixed indicators" if len(odd_hits) == 1 else "Mild/female-leaning traditional indicators")
        male_child_txt = (
            f"{male_ind} ({', '.join(odd_hits) if odd_hits else 'even-sign dominance'}). "
            f"Traditional Jyotish reading only — verify with spouse's D7 & active {act_tag([l5, 'Guru'])}."
        )

        # d. Job promotion & placement
        c_d10_l10 = d10.get(l10, {})
        c_d10_su = d10.get("Surya", {})
        c_status = "Strong elevation window" if (bool(active & {l10, l9, l1, "Surya", "Guru", "Shani"})) else "Steady role consolidation"
        career_txt = (
            f"{c_status}. D1: 10L {_lord_tag(planets, l10)}, H10={occ10 or 'empty'}. "
            f"D10: 10L in {c_d10_l10.get('sign_name','?')} (H{c_d10_l10.get('house','?')}), Surya H{c_d10_su.get('house','?')}. "
            f"{'Hamsa Yoga boosts advisory/leadership authority. ' if has_hamsa else ''}{act_tag([l10, l9, 'Shani', 'Surya'])}."
        )

        # e. Wealth accumulation
        w_d2_l2 = d2.get(l2, {})
        w_d2_l11 = d2.get(l11, {})
        w_upa = _upa_in_houses(upagrahas, [2, 11])
        wealth_txt = (
            f"{'Dhana Yoga active — good compounding potential. ' if has_dhana else 'Steady savings focus. '}"
            f"D1: 2L {_lord_tag(planets, l2)}, 11L {_lord_tag(planets, l11)}. "
            f"D2 Hora: 2L in {w_d2_l2.get('sign_name','?')}, 11L in {w_d2_l11.get('sign_name','?')}. "
            f"{'Watch ' + ', '.join(w_upa) + ' for unexpected expenses. ' if w_upa else ''}{act_tag([l2, l11, 'Guru', 'Shukra'])}."
        )

        # f. Purchase of immovable properties & vehicles
        pr_d12_l4 = d12.get(l4, {})
        pr_tone = "Favourable acquisition window" if bool(active & {l4, "Shukra", "Mangala", l11}) else "Hold/plan financing carefully"
        property_txt = (
            f"{pr_tone}. D1: 4L {_lord_tag(planets, l4)}, H4={occ4 or 'empty'}, Shukra H{planets['Shukra']['d1_house']}, Mangala H{planets['Mangala']['d1_house']}. "
            f"D12/asset link: 4L in {pr_d12_l4.get('sign_name','?')} (H{pr_d12_l4.get('house','?')}). "
            f"{act_tag([l4, 'Shukra', 'Mangala'])}."
        )

        # g. Quality of life
        q_upa = _upa_in_houses(upagrahas, [1, 4, 12])
        q_d30_l1 = d30.get(l1, {})
        quality_txt = (
            f"D1: Lagna Lord {_lord_tag(planets, l1)}, Chandra H{planets['Chandra']['d1_house']} ({planets['Chandra']['rashi_name']}). "
            f"D30 vitality check: 1L in {q_d30_l1.get('sign_name','?')} (H{q_d30_l1.get('house','?')}). "
            f"{'Health/stress note: ' + ', '.join(q_upa) + '. ' if q_upa else ''}{act_tag([l1, 'Chandra', 'Guru'])}."
        )

        # h. Legal suits & disputes in general
        l_upa = _upa_in_houses(upagrahas, [6, 8, 12])
        legal_active = bool(active & {l6, l8, l12, "Mangala", "Shani", "Rahu"})
        legal_tone = "Heightened litigation/dispute caution" if (legal_active and (occ6 or occ8 or l_upa)) else "Manageable — keep documentation tight"
        legal_txt = (
            f"{legal_tone}. D1: 6L {_lord_tag(planets, l6)}, 8L {_lord_tag(planets, l8)}, H6={occ6 or 'empty'}, H8={occ8 or 'empty'}. "
            f"{'Gulika/Maandi alert: ' + ', '.join(l_upa) + '. ' if l_upa else ''}{act_tag([l6, l8, 'Shani', 'Rahu'])}."
        )

        results.append({
            "block": label,
            "dasha_sequence": seq_str,
            "items": [
                {"area": "a. Marriage & Marital Disputes", "prediction": marriage_txt},
                {"area": "b. Progeny", "prediction": progeny_txt},
                {"area": "c. Male Child (Traditional Indicators)", "prediction": male_child_txt},
                {"area": "d. Job Promotion & Placement", "prediction": career_txt},
                {"area": "e. Wealth Accumulation", "prediction": wealth_txt},
                {"area": "f. Immovable Property & Vehicles", "prediction": property_txt},
                {"area": "g. Quality of Life", "prediction": quality_txt},
                {"area": "h. Legal Suits & Disputes (General)", "prediction": legal_txt},
            ],
        })

    return results
