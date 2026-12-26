"""
Classical Vedic Yoga & Nabhasa Yoga Detection Engine
Detects:
1. Nabhasa Yogas (Ashraya, Dala, Akriti, Sankhya — using the 7 Tara Grahas: Sun..Saturn)
2. Pancha Mahapurusha Yogas (Ruchaka, Bhadra, Hamsa, Malavya, Sasa)
3. Major Parashari Yogas (Gaja Kesari, Budhaditya, Chandra-Mangala, Dhana, Raja,
   Viparita Raja, Neecha Bhanga Raja, Kemadruma, Shakata, Kuja/Mangal Dosha)
"""

from typing import Dict, Any, List, Set
from backend.config import RASHIS, RASHI_LORDS, EXALTATION_SIGNS, DEBILITATION_SIGNS

SEVEN_GRAHAS = ["Surya", "Chandra", "Mangala", "Budha", "Guru", "Shukra", "Shani"]
BENEFICS = {"Guru", "Shukra", "Budha", "Chandra"}
MALEFICS = {"Surya", "Mangala", "Shani"}

# Sign modalities (0-indexed: Mesha=0)
MOVABLE = {0, 3, 6, 9}
FIXED = {1, 4, 7, 10}
DUAL = {2, 5, 8, 11}


def _house_of(sign_idx: int, asc_sign_idx: int) -> int:
    return ((sign_idx - asc_sign_idx) % 12) + 1


def detect_nabhasa_yogas(planets: Dict[str, Any], asc_sign_idx: int) -> List[Dict[str, str]]:
    """Detect classical Parashari Nabhasa Yogas from the 7 physical planets."""
    found: List[Dict[str, str]] = []

    signs = [planets[g]["rashi_index"] for g in SEVEN_GRAHAS if g in planets]
    houses = {_house_of(planets[g]["rashi_index"], asc_sign_idx) for g in SEVEN_GRAHAS if g in planets}
    unique_signs = set(signs)
    n_signs = len(unique_signs)

    # 1. Ashraya Yogas
    if all(s in MOVABLE for s in signs):
        found.append({
            "name": "Rajju Yoga",
            "category": "Nabhasa — Ashraya",
            "planets": ", ".join(SEVEN_GRAHAS),
            "effect": "Love of travel, restless initiative, adaptability, and career movement across locations."
        })
    elif all(s in FIXED for s in signs):
        found.append({
            "name": "Musala Yoga",
            "category": "Nabhasa — Ashraya",
            "planets": ", ".join(SEVEN_GRAHAS),
            "effect": "Steadfastness, wealth retention, dignity, pride, and lasting achievements."
        })
    elif all(s in DUAL for s in signs):
        found.append({
            "name": "Nala Yoga",
            "category": "Nabhasa — Ashraya",
            "planets": ", ".join(SEVEN_GRAHAS),
            "effect": "Skilled intellect, balanced adaptability, varied talents, and resourcefulness."
        })

    # 2. Dala Yogas (all benefics or all malefics in kendras 1,4,7,10)
    kendras = {1, 4, 7, 10}
    benefic_houses = {_house_of(planets[g]["rashi_index"], asc_sign_idx) for g in ["Guru", "Shukra", "Budha"] if g in planets}
    malefic_houses = {_house_of(planets[g]["rashi_index"], asc_sign_idx) for g in ["Surya", "Mangala", "Shani"] if g in planets}

    if benefic_houses and benefic_houses.issubset(kendras) and not (malefic_houses & kendras):
        found.append({
            "name": "Mala (Srak) Yoga",
            "category": "Nabhasa — Dala",
            "planets": "Guru, Shukra, Budha",
            "effect": "Comforts, goodwill, tasteful living, and harmonious domestic/social standing."
        })
    if malefic_houses and malefic_houses.issubset(kendras) and not (benefic_houses & kendras):
        found.append({
            "name": "Sarpa (Bhujanga) Yoga",
            "category": "Nabhasa — Dala",
            "planets": "Surya, Mangala, Shani",
            "effect": "Persistence through adversity, struggle before stability, sharp competitive drive."
        })

    # 3. Akriti Yogas (shape-based)
    if houses.issubset({1, 4}):
        found.append({"name": "Gada Yoga", "category": "Nabhasa — Akriti", "planets": "All 7 grahas", "effect": "Effort-driven wealth, technical acumen, and strong determination."})
    elif houses.issubset({1, 7}):
        found.append({"name": "Shakata Yoga (Nabhasa)", "category": "Nabhasa — Akriti", "planets": "All 7 grahas", "effect": "Cyclic ups and downs in livelihood; resilience builds mastery."})
    elif houses.issubset({4, 10}):
        found.append({"name": "Vihaga Yoga", "category": "Nabhasa — Akriti", "planets": "All 7 grahas", "effect": "Frequent movement, diplomacy, mediation, and independence."})
    elif houses.issubset({1, 5, 9}):
        found.append({"name": "Shringataka Yoga", "category": "Nabhasa — Akriti", "planets": "All 7 grahas", "effect": "Strong dharma, fortune, domestic happiness, and principled leadership."})
    elif houses.issubset({2, 6, 10}) or houses.issubset({3, 7, 11}) or houses.issubset({4, 8, 12}):
        found.append({"name": "Hala Yoga", "category": "Nabhasa — Akriti", "planets": "All 7 grahas", "effect": "Hardworking, grounded nature; wealth linked to real assets and sustained labour."})
    elif houses.issubset({1, 4, 7, 10}):
        found.append({"name": "Kamala Yoga", "category": "Nabhasa — Akriti", "planets": "All 7 grahas", "effect": "High stature, leadership, renown, and strong institutional backing."})
    elif houses.isdisjoint({1, 4, 7, 10}):
        found.append({"name": "Vapi Yoga", "category": "Nabhasa — Akriti", "planets": "All 7 grahas", "effect": "Steady accumulation of savings, assets, and lasting family reserves."})

    # Consecutive houses check (4 consecutive houses -> Yupa/Shara/Shakti/Danda)
    sorted_h = sorted(houses)
    if len(sorted_h) <= 4:
        for start in (1, 4, 7, 10):
            span = {((start - 1 + k) % 12) + 1 for k in range(4)}
            if houses.issubset(span):
                map_name = {
                    1: ("Yupa Yoga", "Self-restraint, ethical conduct, spiritual discipline."),
                    4: ("Shara Yoga", "Sharp focus, technical skill, decisive execution."),
                    7: ("Shakti Yoga", "Resilience under pressure; strength grows in midlife."),
                    10: ("Danda Yoga", "Independent path, austere discipline, service orientation."),
                }
                yn, ye = map_name[start]
                found.append({"name": yn, "category": "Nabhasa — Akriti", "planets": "All 7 grahas", "effect": ye})
                break

    # 7 consecutive houses check (Nauka, Kuta, Chhatra, Chapa)
    for start, yn, ye in [
        (1, "Nauka Yoga", "Fame, travel, financial ambition, and broad reach."),
        (4, "Kuta Yoga", "Strategic mind, guarded speech, self-made authority."),
        (7, "Chhatra Yoga", "Protective influence, respect from peers, comfortable later life."),
        (10, "Chapa Yoga", "Bold leadership, perseverance, decisive action in disputes."),
    ]:
        span = {((start - 1 + k) % 12) + 1 for k in range(7)}
        if houses == span:
            found.append({"name": yn, "category": "Nabhasa — Akriti", "planets": "All 7 grahas", "effect": ye})

    # 4. Sankhya Yogas (count of occupied signs)
    sankhya_map = {
        1: ("Gola Yoga", "Single-pointed focus; extreme concentration of karma in one life area."),
        2: ("Yuga Yoga", "Polarized life themes; strong self-reliance and resilience."),
        3: ("Shula Yoga", "Sharp intellect, courageous temperament, periods of intense competition."),
        4: ("Kedara Yoga", "Productive, resourceful, good with property, assets, and service."),
        5: ("Pasha Yoga", "Strong family/social bonds, skilled in alliances, contracts, and stewardship."),
        6: ("Damini Yoga", "Generous, helpful, broad network, steady growth through cooperation."),
        7: ("Veena (Vallaki) Yoga", "Versatile, refined tastes, diplomatic skill, multi-dimensional success."),
    }
    if n_signs in sankhya_map:
        sn, se = sankhya_map[n_signs]
        found.append({
            "name": sn,
            "category": "Nabhasa — Sankhya",
            "planets": f"7 grahas across {n_signs} signs",
            "effect": se,
        })

    return found


def detect_all_yogas(planets: Dict[str, Any], asc_sign_idx: int) -> List[Dict[str, str]]:
    """Detect both classical Parashari yogas and Nabhasa yogas."""
    yogas: List[Dict[str, str]] = []

    def s_of(name: str) -> int:
        return planets[name]["rashi_index"]

    def h_of(name: str) -> int:
        return planets[name]["d1_house"]

    def lord_of_house(h_num: int) -> str:
        return RASHI_LORDS[(asc_sign_idx + h_num - 1) % 12]

    # 1. Pancha Mahapurusha Yogas
    pm_rules = [
        ("Mangala", "Ruchaka Yoga", {0, 7, 9}, "Commanding courage, leadership, authority, and victory in disputes."),
        ("Budha", "Bhadra Yoga", {2, 5}, "Sharp intellect, analytical speech, commercial skill, and eloquence."),
        ("Guru", "Hamsa Yoga", {3, 8, 11}, "Wisdom, ethical authority, respected counsel, and auspicious protection."),
        ("Shukra", "Malavya Yoga", {1, 6, 11}, "Refined lifestyle, artistic flair, marital charm, and material comforts."),
        ("Shani", "Sasa Yoga", {6, 9, 10}, "Discipline, administrative power, enduring authority, and mass influence."),
    ]
    for graha, y_name, strong_signs, effect in pm_rules:
        if graha in planets and s_of(graha) in strong_signs and h_of(graha) in {1, 4, 7, 10}:
            yogas.append({
                "name": y_name,
                "category": "Pancha Mahapurusha",
                "planets": f"{graha} (H{h_of(graha)}, {planets[graha]['rashi_name']})",
                "effect": effect,
            })

    # 2. Gaja Kesari Yoga (Jupiter in kendra from Moon)
    if "Guru" in planets and "Chandra" in planets:
        diff = (s_of("Guru") - s_of("Chandra")) % 12
        if diff in {0, 3, 6, 9}:
            yogas.append({
                "name": "Gaja Kesari Yoga",
                "category": "Major Parashari",
                "planets": f"Guru (H{h_of('Guru')}) & Chandra (H{h_of('Chandra')})",
                "effect": "Respectable reputation, wise judgement, enduring goodwill, and recovery from setbacks.",
            })

    # 3. Budhaditya Yoga (Sun + Mercury same sign)
    if "Surya" in planets and "Budha" in planets and s_of("Surya") == s_of("Budha"):
        yogas.append({
            "name": "Budhaditya Yoga",
            "category": "Major Parashari",
            "planets": f"Surya & Budha (H{h_of('Surya')})",
            "effect": "Analytical brilliance, strategic planning, administrative intelligence, and communication edge.",
        })

    # 4. Chandra-Mangala Yoga
    if "Chandra" in planets and "Mangala" in planets:
        diff = (s_of("Mangala") - s_of("Chandra")) % 12
        if diff in {0, 6}:
            yogas.append({
                "name": "Chandra-Mangala Yoga",
                "category": "Dhana / Wealth",
                "planets": f"Chandra (H{h_of('Chandra')}) & Mangala (H{h_of('Mangala')})",
                "effect": "Enterprise-driven earnings, bold financial instinct, and assertive temperament.",
            })

    # 5. Neecha Bhanga Raja Yoga (debilitated planet cancelled by strong dispositor in kendra)
    for g_name, deb_sign in DEBILITATION_SIGNS.items():
        if g_name in SEVEN_GRAHAS and s_of(g_name) == deb_sign:
            dispositor = RASHI_LORDS[deb_sign]
            if dispositor in planets:
                disp_h_lagna = h_of(dispositor)
                disp_h_moon = ((s_of(dispositor) - s_of("Chandra")) % 12) + 1
                if disp_h_lagna in {1, 4, 7, 10} or disp_h_moon in {1, 4, 7, 10}:
                    yogas.append({
                        "name": f"Neecha Bhanga Raja Yoga ({g_name})",
                        "category": "Raja Yoga",
                        "planets": f"{g_name} (debilitated, cancelled by {dispositor})",
                        "effect": f"Initial delays or challenges in {g_name}'s domain transform into notable strength and elevation.",
                    })

    # 6. Viparita Raja Yoga (lords of 6, 8, 12 placed in 6, 8, or 12)
    dusthana = {6, 8, 12}
    for h_num, y_name, desc in [
        (6, "Harsha Yoga (Viparita)", "Victory over rivals, resilience in legal/work disputes, strong recovery capacity."),
        (8, "Sarala Yoga (Viparita)", "Fearlessness, survival instinct, sudden gains through crisis or transformation."),
        (12, "Vimala Yoga (Viparita)", "Controlled expenditure, independence, and dignity in foreign/solitary matters."),
    ]:
        l_g = lord_of_house(h_num)
        if l_g in planets and h_of(l_g) in dusthana:
            yogas.append({
                "name": y_name,
                "category": "Viparita Raja Yoga",
                "planets": f"{h_num}th lord {l_g} in H{h_of(l_g)}",
                "effect": desc,
            })

    # 7. Raja Yoga (Kendra + Trikona lord conjunction)
    kendra_lords = {lord_of_house(h) for h in (1, 4, 7, 10)}
    trikona_lords = {lord_of_house(h) for h in (1, 5, 9)}
    for kl in kendra_lords:
        for tl in trikona_lords:
            if kl != tl and kl in planets and tl in planets and s_of(kl) == s_of(tl):
                yogas.append({
                    "name": f"Raja Yoga ({kl} + {tl})",
                    "category": "Raja Yoga",
                    "planets": f"{kl} & {tl} conjunct in H{h_of(kl)}",
                    "effect": "Status elevation, authority, and meaningful progress during their Dasha/Antardasha.",
                })

    # 8. Dhana Yoga (2nd and 11th / 5th / 9th lord conjunction)
    wealth_lords = [lord_of_house(h) for h in (2, 11, 5, 9)]
    seen_pairs: Set[tuple] = set()
    for i in range(len(wealth_lords)):
        for j in range(i + 1, len(wealth_lords)):
            a, b = wealth_lords[i], wealth_lords[j]
            pair = tuple(sorted((a, b)))
            if a != b and pair not in seen_pairs and a in planets and b in planets and s_of(a) == s_of(b):
                seen_pairs.add(pair)
                yogas.append({
                    "name": f"Dhana Yoga ({a} + {b})",
                    "category": "Dhana / Wealth",
                    "planets": f"{a} & {b} conjunct in H{h_of(a)}",
                    "effect": "Compounding wealth accumulation potential, especially in active Dasha periods.",
                })

    # 9. Kuja / Mangal Dosha (Mars in 1, 2, 4, 7, 8, 12 from Lagna)
    if "Mangala" in planets and h_of("Mangala") in {1, 2, 4, 7, 8, 12}:
        yogas.append({
            "name": "Kuja (Mangal) Dosha",
            "category": "Marital / Dosha",
            "planets": f"Mangala in H{h_of('Mangala')} ({planets['Mangala']['rashi_name']})",
            "effect": "Heightened intensity/friction in marriage & partnerships; requires matching and mature communication.",
        })

    # 10. Nabhasa Yogas
    yogas.extend(detect_nabhasa_yogas(planets, asc_sign_idx))

    return yogas
