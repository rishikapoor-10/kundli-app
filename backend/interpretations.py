"""
Integrated Vedic Astrological Interpretive Engine
Implements the mandatory 8-column structured analysis tables:
Columns:
1. Life Area / House
2. D1 Analysis
3. D9 / Supporting Analysis
4. Chandra Analysis
5. Relevant Divisional Chart
6. Upagraha Impact
7. Overall Interpretation
8. Recommendations / Remedies (MANDATORY LAST COLUMN)

Covers all 12 houses and major life areas:
- House 1: Self, constitution, vitality, personal direction
- House 2: Wealth, speech, family resources, accumulation (D2)
- House 3: Siblings, courage, initiative, communication (D3)
- House 4: Home, property, mother, emotional stability, vehicle (D12/D4)
- House 5: Children, intelligence, creativity, purva punya (D7)
- House 6: Work, service, health, competition, debts
- House 7: Marriage, partnerships, public contracts, spouse (D9)
- House 8: Transformation, longevity, shared finances, vulnerabilities (D30)
- House 9: Dharma, higher learning, fortune, spiritual wisdom
- House 10: Career, profession, public status, authority (D10)
- House 11: Gains, networks, friendships, elder siblings, desires
- House 12: Expenditure, isolation, foreign travel, moksha, subtle karma (D60)
"""

from typing import Dict, Any, List
from backend.config import RASHIS, RASHI_LORDS, EXALTATION_SIGNS, DEBILITATION_SIGNS


HOUSE_TOPICS = [
    {
        "house": 1,
        "title": "House 1 — Self, Vitality & Direction",
        "theme": "Physical health, constitution, natural disposition, self-expression, and life direction",
        "divisional_code": "D1",
        "traditional_karaka": "Surya",
        "upagraha_focus": ["Kaala", "Dhuma"]
    },
    {
        "house": 2,
        "title": "House 2 — Wealth, Lineage & Speech",
        "theme": "Financial accumulation, family heritage, speech, sustenance, and liquid assets",
        "divisional_code": "D2",
        "traditional_karaka": "Guru",
        "upagraha_focus": ["Arthaprahaara", "Gulika"]
    },
    {
        "house": 3,
        "title": "House 3 — Siblings, Initiative & Courage",
        "theme": "Courage, vitality, physical prowess, younger siblings, short journeys, and communications",
        "divisional_code": "D3",
        "traditional_karaka": "Mangala",
        "upagraha_focus": ["Vyatipaata", "Mrityu"]
    },
    {
        "house": 4,
        "title": "House 4 — Home, Mother & Peace of Mind",
        "theme": "Domestic foundations, maternal bond, fixed assets, landed property, and psychological peace",
        "divisional_code": "D12",
        "traditional_karaka": "Chandra",
        "upagraha_focus": ["Parivesha", "Maandi"]
    },
    {
        "house": 5,
        "title": "House 5 — Children, Intellect & Creativity",
        "theme": "Intellectual acumen, progeny, romantic ventures, creative self-expression, and past merit",
        "divisional_code": "D7",
        "traditional_karaka": "Guru",
        "upagraha_focus": ["Indrachaapa", "Dhuma"]
    },
    {
        "house": 6,
        "title": "House 6 — Daily Work, Health & Obstacles",
        "theme": "Daily duties, service, physical resilience, acute illness, disputes, and competitive stamina",
        "divisional_code": "D30",
        "traditional_karaka": "Mangala",
        "upagraha_focus": ["Gulika", "Mrityu"]
    },
    {
        "house": 7,
        "title": "House 7 — Marriage, Spouse & Partnerships",
        "theme": "Marital dynamics, long-term companions, business associations, and public outreach",
        "divisional_code": "D9",
        "traditional_karaka": "Shukra",
        "upagraha_focus": ["Vyatipaata", "Maandi"]
    },
    {
        "house": 8,
        "title": "House 8 — Longevity, Transformation & Vulnerabilities",
        "theme": "Karmic crises, occult studies, unexpected windfalls, research, chronic vulnerabilities",
        "divisional_code": "D30",
        "traditional_karaka": "Shani",
        "upagraha_focus": ["Mrityu", "Kaala", "Gulika"]
    },
    {
        "house": 9,
        "title": "House 9 — Dharma, Fortune & Higher Wisdom",
        "theme": "Philosophical principles, higher learning, teachers, father, pilgrimage, and providential grace",
        "divisional_code": "D9",
        "traditional_karaka": "Guru",
        "upagraha_focus": ["Indrachaapa", "Upaketu"]
    },
    {
        "house": 10,
        "title": "House 10 — Career, Social Standing & Authority",
        "theme": "Professional trajectory, public reputation, leadership responsibilities, and achievements",
        "divisional_code": "D10",
        "traditional_karaka": "Budha",
        "upagraha_focus": ["Arthaprahaara", "Kaala"]
    },
    {
        "house": 11,
        "title": "House 11 — Gains, Alliances & Aspirational Goals",
        "theme": "Financial profits, social networks, community affiliations, elder siblings, and realized dreams",
        "divisional_code": "D2",
        "traditional_karaka": "Guru",
        "upagraha_focus": ["Indrachaapa", "Arthaprahaara"]
    },
    {
        "house": 12,
        "title": "House 12 — Expenditure, Solitude & Spiritual Karma",
        "theme": "Subtle expenses, retreats, foreign lands, sleep patterns, sub-conscious resolution, and moksha",
        "divisional_code": "D60",
        "traditional_karaka": "Shani",
        "upagraha_focus": ["Upaketu", "Maandi"]
    }
]


def generate_interpretation_report(
    planets: Dict[str, Any],
    cusps: Dict[int, float],
    divisional_charts: Dict[str, Any],
    chandra_kundli: Dict[str, Any],
    upagrahas: Dict[str, Any],
    bhava_chalit: Dict[str, Any]
) -> List[Dict[str, str]]:
    """
    Synthesize complete 8-column structured analysis rows matching Section 11 requirements.
    
    Columns:
    1. Life Area / House
    2. D1 Analysis
    3. D9 / Supporting Analysis
    4. Chandra Analysis
    5. Relevant Divisional Chart
    6. Upagraha Impact
    7. Overall Interpretation
    8. Recommendations / Remedies (Mandatory final column)
    """
    rows = []
    
    # Identify which planets occupy which D1 house
    # We also have the Bhava Chalit house
    d1_occupants = {h: [] for h in range(1, 13)}
    for p_name, p_data in planets.items():
        h = p_data.get("d1_house", 1)
        d1_occupants[h].append(p_name)
        
    for item in HOUSE_TOPICS:
        h_num = item["house"]
        div_code = item["divisional_code"]
        div_chart = divisional_charts.get(div_code, {})
        
        # 1. D1 House Analysis
        cusp_lon = cusps.get(h_num, 0.0)
        cusp_rashi_idx = int(cusp_lon // 30)
        house_lord = RASHI_LORDS[cusp_rashi_idx]
        lord_data = planets.get(house_lord, {})
        lord_house = lord_data.get("d1_house", 1)
        lord_rashi = lord_data.get("rashi_name", "")
        lord_speed = lord_data.get("is_retrograde", False)
        occupants = d1_occupants[h_num]
        
        d1_text = (
            f"Cusp at {cusp_lon:.2f}° in {RASHIS[cusp_rashi_idx]}. "
            f"Lord is {house_lord} placed in House {lord_house} ({lord_rashi})"
            f"{' [Retrograde]' if lord_speed else ''}. "
            f"Occupants: {', '.join(occupants) if occupants else 'None (empty bhava)'}."
        )
        
        # 2. D9 / Supporting Analysis
        d9_chart = divisional_charts.get("D9", {})
        d9_placements = d9_chart.get("placements", {})
        lord_d9_sign = d9_placements.get(house_lord, {}).get("sign_name", "N/A")
        lord_d9_house = d9_placements.get(house_lord, {}).get("house", "N/A")
        d9_text = (
            f"House lord {house_lord} in D9 Navamsa occupies {lord_d9_sign} (House {lord_d9_house}). "
            f"Evaluates internal strength and foundational integrity for {item['theme'].split(',')[0]}."
        )
        
        # 3. Chandra Analysis (House from Chandra Lagna)
        moon_data = planets.get("Chandra", {})
        moon_rashi_idx = moon_data.get("rashi_index", 0)
        chandra_house_num = ((cusp_rashi_idx - moon_rashi_idx) % 12) + 1
        chandra_text = (
            f"Corresponds to House {chandra_house_num} from Chandra Lagna ({moon_data.get('rashi_name', '')}). "
            f"Indicates emotional experience, subjective satisfaction and mental inclination."
        )
        
        # 4. Relevant Divisional Chart
        div_placements = div_chart.get("placements", {})
        div_lord_info = div_placements.get(house_lord, {})
        div_name = div_chart.get("name", div_code)
        div_text = (
            f"{div_code} ({div_name}): Lord {house_lord} in {div_lord_info.get('sign_name', 'N/A')} "
            f"(House {div_lord_info.get('house', 'N/A')}). "
            f"Focal area: {div_chart.get('purpose', '')}."
        )
        
        # 5. Upagraha Impact
        upagraha_hits = []
        for upa_name in item["upagraha_focus"]:
            upa_info = upagrahas.get(upa_name, {})
            if upa_info:
                upagraha_hits.append(f"{upa_name} in H{upa_info.get('house', '?')} ({upa_info.get('rashi_name', '')})")
        upagraha_text = (
            f"Monitored Upagrahas: {', '.join(upagraha_hits)}. "
            f"Influences karmic timing, pressure points, and subtle impediments."
        )
        
        # 6. Overall Interpretation
        # Synthesize based on lord strength, occupants, and divisional dignity
        has_benefic = any(p in occupants for p in ["Guru", "Shukra", "Budha"])
        has_malefic = any(p in occupants for p in ["Shani", "Mangala", "Rahu", "Ketu"])
        if has_benefic and not has_malefic:
            synthesis = (
                f"Favorable and constructive indications. Natural benefic influence fosters steady fruition and stability in {item['theme'].lower()}."
            )
        elif has_malefic and not has_benefic:
            synthesis = (
                f"Intense transformational energy with demands for discipline. Karmic friction and effort are required to overcome initial delays."
            )
        else:
            synthesis = (
                f"Balanced indications showing mixed opportunities and responsibilities. Progress develops through deliberate personal effort and alignment."
            )
            
        overall_text = (
            f"{synthesis} D1 lord {house_lord} links House {h_num} with House {lord_house}, connecting these life domains. "
            f"Supported by {div_code} and checked against Chandra perspective."
        )
        
        # 7. Recommendations / Remedies (MANDATORY LAST COLUMN)
        remedy_text = generate_specific_remedy(h_num, house_lord, occupants, has_malefic)
        
        rows.append({
            "life_area": item["title"],
            "d1_analysis": d1_text,
            "d9_supporting_analysis": d9_text,
            "chandra_analysis": chandra_text,
            "relevant_divisional_chart": div_text,
            "upagraha_impact": upagraha_text,
            "overall_interpretation": overall_text,
            "recommendations_remedies": remedy_text
        })
        
    return rows


def generate_specific_remedy(
    house_num: int,
    house_lord: str,
    occupants: List[str],
    has_malefic: bool
) -> str:
    """
    Constructs respectful, culturally authentic, and practical traditional remedies.
    Avoids expensive rituals or false guarantees; emphasizes dana (charity), seva (service),
    reflective practice, and mindful discipline.
    """
    remedy_map = {
        "Surya": "Offer water (Arghya) with gratitude at sunrise; cultivate direct truthfulness; support elder mentors or father figures.",
        "Chandra": "Practice reflective meditation and mindful hydration; honor mother figures; observe calm fasting or serene silence on Purnima.",
        "Mangala": "Channel physical drive through disciplined exercise or yoga; practice patience in communication; donate red lentils or support physical laborers.",
        "Budha": "Support education for underprivileged students; maintain careful bookkeeping; chant the Vishnu Sahasranama or cultivate honest speech.",
        "Guru": "Engage in charitable contributions to schools or places of learning; honor teachers; study sacred or philosophical texts on Thursdays.",
        "Shukra": "Support artistic or women's empowerment initiatives; foster aesthetic harmony at home; avoid discord in marital agreements.",
        "Shani": "Serve the elderly, differently-abled, or daily wage workers with humility; maintain punctuality; chant the Hanuman Chalisa on Saturdays.",
        "Rahu": "Maintain personal transparency; avoid unverified speculative investments; donate dark-colored blankets or food to those in genuine need.",
        "Ketu": "Practice introspection, non-attachment, and quiet meditation; support shelters for stray animals or spiritual ashrams."
    }
    
    primary_remedy = remedy_map.get(house_lord, "Cultivate regular contemplative practice and ethical conduct.")
    
    if has_malefic:
        return f"Focus: Balancing {house_lord} lordship and energetic pressure. Practice: {primary_remedy} Commitment: Daily mindfulness, charitable service (dana), and avoiding hasty reactive choices."
    else:
        return f"Focus: Nourishing positive potential of {house_lord}. Practice: {primary_remedy} Action: Harness existing strengths through consistent discipline and service."
