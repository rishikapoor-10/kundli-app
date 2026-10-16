"""
Additional House Systems Calculation Engine
Implements:
1. Shri Pati Paddhati (Sripati):
   - Cusps are the Bhava Madhyas (centers of houses).
   - Starts from Ascendant and MC, dividing the quadrants into 3 equal portions (Porphyry style),
     and then computes Bhava Sandhis (intermediate junctions) as midpoints between adjacent Madhyas.
2. Bhava Chalit:
   - Evaluates planetary house occupation based on Bhava Sandhis (boundaries).
   - A planet's Nirayana longitude is tested against the start and end of each Bhava.
   - Explains clearly when a planet shifts Bhava relative to its Rashi (sign).
3. Chandra Kundli (Moon Chart):
   - Re-indexes houses using the Moon's Rashi as House 1 (Chandra Lagna).
"""

from typing import Dict, Any, List
import swisseph as swe


def normalize_deg(deg: float) -> float:
    return deg % 360.0


def compute_sripati_houses(asc_deg: float, mc_deg: float) -> Dict[str, Any]:
    """
    Compute Shri Pati Paddhati (Sripati) house cusps (Bhava Madhyas) and Sandhis (boundaries).
    
    Traditional Sripati Rules:
    - 1st House Madhya = Ascendant
    - 10th House Madhya = MC
    - 7th House Madhya = (Ascendant + 180°) % 360
    - 4th House Madhya = (MC + 180°) % 360
    
    - Quadrant 1 (Houses 10 to 1): Arc = (Asc - MC) % 360. Divided into 3 equal parts.
      11th Madhya = (MC + Arc / 3) % 360
      12th Madhya = (MC + 2 * Arc / 3) % 360
      
    - Quadrant 2 (Houses 1 to 4): Arc = (IC - Asc) % 360. Divided into 3 equal parts.
      2nd Madhya = (Asc + Arc / 3) % 360
      3rd Madhya = (Asc + 2 * Arc / 3) % 360
      
    - Opposite Madhyas:
      5th = (11th + 180°) % 360
      6th = (12th + 180°) % 360
      8th = (2nd + 180°) % 360
      9th = (3rd + 180°) % 360
      
    - Bhava Sandhis (junctions): Midpoint between two consecutive Bhava Madhyas.
    """
    asc = normalize_deg(asc_deg)
    mc = normalize_deg(mc_deg)
    desc = normalize_deg(asc + 180.0)
    ic = normalize_deg(mc + 180.0)
    
    arc_10_to_1 = (asc - mc) % 360.0
    part_10_1 = arc_10_to_1 / 3.0
    cusp_11 = normalize_deg(mc + part_10_1)
    cusp_12 = normalize_deg(mc + 2.0 * part_10_1)
    
    arc_1_to_4 = (ic - asc) % 360.0
    part_1_4 = arc_1_to_4 / 3.0
    cusp_2 = normalize_deg(asc + part_1_4)
    cusp_3 = normalize_deg(asc + 2.0 * part_1_4)
    
    madhyas = {
        1: asc,
        2: cusp_2,
        3: cusp_3,
        4: ic,
        5: normalize_deg(cusp_11 + 180.0),
        6: normalize_deg(cusp_12 + 180.0),
        7: desc,
        8: normalize_deg(cusp_2 + 180.0),
        9: normalize_deg(cusp_3 + 180.0),
        10: mc,
        11: cusp_11,
        12: cusp_12
    }
    
    # Compute Bhava Sandhis (boundaries between houses)
    sandhis = {}
    for h in range(1, 13):
        next_h = 1 if h == 12 else h + 1
        m1 = madhyas[h]
        m2 = madhyas[next_h]
        diff = (m2 - m1) % 360.0
        sandhi = normalize_deg(m1 + diff / 2.0)
        sandhis[h] = sandhi  # boundary between house h and house h+1
        
    return {
        "bhava_madhyas": madhyas,
        "bhava_sandhis": sandhis,
        "method": "Shri Pati Paddhati (Sripati House Center / Bhava Madhya)"
    }


def compute_bhava_chalit(
    planets_nirayana: Dict[str, float],
    bhava_sandhis: Dict[int, float]
) -> Dict[str, Any]:
    """
    Determine Bhava Chalit placements for all planets using the house boundary sandhis.
    House H spans from Sandhi(H-1) to Sandhi(H).
    Sandhi 12 is boundary between 12 and 1 (House 1 start).
    """
    bhava_placements = {}
    shifts = []
    
    for name, lon in planets_nirayana.items():
        assigned_bhava = 1
        # Check all 12 bhavas
        for h in range(1, 13):
            prev_sandhi = bhava_sandhis[12 if h == 1 else h - 1]
            cur_sandhi = bhava_sandhis[h]
            
            # Distance from start to planet vs start to end
            span = (cur_sandhi - prev_sandhi) % 360.0
            pos = (lon - prev_sandhi) % 360.0
            
            if 0.0 <= pos < span:
                assigned_bhava = h
                break
                
        rashi_idx = int(lon // 30) + 1  # 1-indexed Rashi
        bhava_placements[name] = {
            "bhava": assigned_bhava,
            "rashi_number": rashi_idx,
            "nirayana_lon": lon
        }
        
    return {
        "placements": bhava_placements,
        "method": "Bhava Chalit based on Sripati Sandhi Boundaries"
    }


def compute_chandra_kundli(
    planets_nirayana: Dict[str, float],
    moon_nirayana_deg: float
) -> Dict[str, Any]:
    """
    Chandra Kundli (Moon Chart):
    Sets Chandra Lagna as the 1st House (the Rashi containing the Moon).
    Re-indexes all house numbers relative to Chandra Lagna.
    """
    moon_rashi = int(moon_nirayana_deg // 30)  # 0 to 11
    chandra_houses = {}
    
    for name, lon in planets_nirayana.items():
        p_rashi = int(lon // 30)
        # House from Moon (1-indexed)
        h_from_moon = ((p_rashi - moon_rashi) % 12) + 1
        chandra_houses[name] = {
            "house_from_moon": h_from_moon,
            "rashi_index": p_rashi,
            "longitude": lon
        }
        
    return {
        "moon_rashi_index": moon_rashi,
        "moon_rashi_number": moon_rashi + 1,
        "chandra_lagna_deg": moon_nirayana_deg,
        "placements": chandra_houses,
        "method": "Chandra Kundli (Moon-centred Sidereal Chart)"
    }
