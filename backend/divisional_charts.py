"""
Divisional Charts Engine (Parashari Varga System)
Calculates all requested divisional charts:
- D1: Rashi (1 division of 30°)
- D2: Hora (2 divisions of 15°)
- D3: Drekkana (3 divisions of 10°)
- D7: Saptamsa (7 divisions of 4°17'08.57")
- D9: Navamsa (9 divisions of 3°20')
- D10: Dasamsa (10 divisions of 3°)
- D12: Dwadasamsa (12 divisions of 2°30')
- D30: Trimsamsa (5 unequal divisions of 5°, 5°, 8°, 7°, 5°)
- D60: Shashtiamsa (60 divisions of 0°30')
"""

from typing import Dict, Any, List
from backend.config import RASHIS


def normalize_deg(deg: float) -> float:
    return deg % 360.0


def get_rashi_and_rem(deg: float) -> (int, float):
    norm = normalize_deg(deg)
    rashi = int(norm // 30)  # 0 to 11
    rem = norm % 30.0
    return rashi, rem


# --- D1 Rashi ---
def calc_d1(deg: float) -> int:
    rashi, _ = get_rashi_and_rem(deg)
    return rashi


# --- D2 Hora (Parashari rule) ---
def calc_d2(deg: float) -> int:
    """
    Parashari Hora:
    In Odd signs: 1st half (0-15°) belongs to Surya (Simha = 4), 2nd half (15-30°) to Chandra (Karka = 3).
    In Even signs: 1st half (0-15°) belongs to Chandra (Karka = 3), 2nd half (15-30°) to Surya (Simha = 4).
    """
    rashi, rem = get_rashi_and_rem(deg)
    is_odd = (rashi % 2 == 0)  # 0 (Mesha) is 1st sign (odd)
    if is_odd:
        return 4 if rem < 15.0 else 3
    else:
        return 3 if rem < 15.0 else 4


# --- D3 Drekkana (Parashari rule) ---
def calc_d3(deg: float) -> int:
    """
    Parashari Drekkana:
    1st decanate (0-10°): Same sign.
    2nd decanate (10-20°): 5th from the sign.
    3rd decanate (20-30°): 9th from the sign.
    """
    rashi, rem = get_rashi_and_rem(deg)
    part = int(rem // 10.0)
    if part == 0:
        return rashi
    elif part == 1:
        return (rashi + 4) % 12
    else:
        return (rashi + 8) % 12


# --- D7 Saptamsa (Parashari rule) ---
def calc_d7(deg: float) -> int:
    """
    Parashari Saptamsa:
    Each part is 30/7 = 4.2857142857°
    In Odd signs: Count starts from the same sign.
    In Even signs: Count starts from the 7th sign from it.
    """
    rashi, rem = get_rashi_and_rem(deg)
    part = int(rem / (30.0 / 7.0))
    if part >= 7:
        part = 6
    is_odd = (rashi % 2 == 0)
    start_sign = rashi if is_odd else (rashi + 6) % 12
    return (start_sign + part) % 12


# --- D9 Navamsa (Parashari rule) ---
def calc_d9(deg: float) -> int:
    """
    Parashari Navamsa:
    Each part is 3°20' (3.333333°).
    Count starts from:
    - Fiery signs (Mesha, Simha, Dhanu): Mesha (0)
    - Earthy signs (Vrishabha, Kanya, Makara): Makara (9)
    - Airy signs (Mithuna, Tula, Kumbha): Tula (6)
    - Watery signs (Karka, Vrishchika, Meena): Karka (3)
    """
    rashi, rem = get_rashi_and_rem(deg)
    part = int(rem / (30.0 / 9.0))
    if part >= 9:
        part = 8
        
    element = rashi % 4
    if element == 0:    # Fire (0, 4, 8)
        start = 0
    elif element == 1:  # Earth (1, 5, 9)
        start = 9
    elif element == 2:  # Air (2, 6, 10)
        start = 6
    else:               # Water (3, 7, 11)
        start = 3
        
    return (start + part) % 12


# --- D10 Dasamsa (Parashari rule) ---
def calc_d10(deg: float) -> int:
    """
    Parashari Dasamsa:
    Each part is 3°.
    In Odd signs: Count starts from the sign itself.
    In Even signs: Count starts from the 9th sign from it.
    """
    rashi, rem = get_rashi_and_rem(deg)
    part = int(rem // 3.0)
    if part >= 10:
        part = 9
    is_odd = (rashi % 2 == 0)
    start_sign = rashi if is_odd else (rashi + 8) % 12
    return (start_sign + part) % 12


# --- D12 Dwadasamsa (Parashari rule) ---
def calc_d12(deg: float) -> int:
    """
    Parashari Dwadasamsa:
    Each part is 2°30' (2.5°).
    Count always starts from the sign itself.
    """
    rashi, rem = get_rashi_and_rem(deg)
    part = int(rem / 2.5)
    if part >= 12:
        part = 11
    return (rashi + part) % 12


# --- D30 Trimsamsa (Parashari rule) ---
def calc_d30(deg: float) -> int:
    """
    Parashari Trimsamsa (unequal divisions):
    Odd signs:
    - 0° - 5°: Mangala (Mesha = 0)
    - 5° - 10°: Shani (Kumbha = 10)
    - 10° - 18°: Guru (Dhanu = 8)
    - 18° - 25°: Budha (Mithuna = 2)
    - 25° - 30°: Shukra (Tula = 6)
    
    Even signs:
    - 0° - 5°: Shukra (Vrishabha = 1)
    - 5° - 12°: Budha (Kanya = 5)
    - 12° - 20°: Guru (Meena = 11)
    - 20° - 25°: Shani (Makara = 9)
    - 25° - 30°: Mangala (Vrishchika = 7)
    """
    rashi, rem = get_rashi_and_rem(deg)
    is_odd = (rashi % 2 == 0)
    if is_odd:
        if rem < 5.0:
            return 0   # Mesha
        elif rem < 10.0:
            return 10  # Kumbha
        elif rem < 18.0:
            return 8   # Dhanu
        elif rem < 25.0:
            return 2   # Mithuna
        else:
            return 6   # Tula
    else:
        if rem < 5.0:
            return 1   # Vrishabha
        elif rem < 12.0:
            return 5   # Kanya
        elif rem < 20.0:
            return 11  # Meena
        elif rem < 25.0:
            return 9   # Makara
        else:
            return 7   # Vrishchika


# --- D60 Shashtiamsa (Parashari rule) ---
def calc_d60(deg: float) -> int:
    """
    Parashari Shashtiamsa:
    Each part is 0°30' (0.5°).
    Count starts from the sign itself (or sign + part % 12).
    """
    rashi, rem = get_rashi_and_rem(deg)
    part = int(rem / 0.5)
    if part >= 60:
        part = 59
    return (rashi + part) % 12


DIVISIONAL_FUNCS = {
    "D1": (calc_d1, "Rashi", "Core natal placements, physical body and life path"),
    "D2": (calc_d2, "Hora", "Wealth, finances, resources and lineage accumulation"),
    "D3": (calc_d3, "Drekkana", "Siblings, vitality, courage, drive and initiative"),
    "D7": (calc_d7, "Saptamsa", "Progeny, creative continuity, children and lineage"),
    "D9": (calc_d9, "Navamsa", "Dharma, marriage, partnerships and inner spiritual strength"),
    "D10": (calc_d10, "Dasamsa", "Career, profession, social standing and karmic deeds"),
    "D12": (calc_d12, "Dwadasamsa", "Parents, ancestral karma and inherited traits"),
    "D30": (calc_d30, "Trimsamsa", "Misfortunes, challenges, chronic obstacles and health vulnerabilities"),
    "D60": (calc_d60, "Shashtiamsa", "Subtle past life karma, root destiny and fine-grained vitality")
}


def compute_all_divisional_charts(
    planets_nirayana: Dict[str, float],
    ascendant_nirayana: float
) -> Dict[str, Any]:
    """
    Computes all 9 requested divisional charts (D1, D2, D3, D7, D9, D10, D12, D30, D60)
    for all grahas and the Ascendant.
    """
    charts = {}
    for code, (func, name, purpose) in DIVISIONAL_FUNCS.items():
        div_asc = func(ascendant_nirayana)
        placements = {}
        for p_name, p_lon in planets_nirayana.items():
            sign_idx = func(p_lon)
            # Calculate house from the divisional Ascendant
            house_num = ((sign_idx - div_asc) % 12) + 1
            placements[p_name] = {
                "sign_index": sign_idx,
                "sign_name": RASHIS[sign_idx],
                "house": house_num,
                "nirayana_lon": p_lon
            }
        charts[code] = {
            "code": code,
            "name": name,
            "purpose": purpose,
            "ascendant_sign_index": div_asc,
            "ascendant_sign_name": RASHIS[div_asc],
            "placements": placements
        }
    return charts
