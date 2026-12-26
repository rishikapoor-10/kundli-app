"""
Core Astrological Calculation Service
Integrates:
- Swiss Ephemeris sidereal engine (Lahiri mode)
- RAMC and correction parameters
- Placidus house derivation (Sayana to Nirayana)
- All 9 Divisional charts (D1, D2, D3, D7, D9, D10, D12, D30, D60)
- Additional house systems (Sripati, Bhava Chalit, Chandra Kundli)
- 10 Traditional Upagrahas
- Integrated 8-column interpretation engine
"""

from datetime import datetime
import zoneinfo
from typing import Dict, Any, Optional
import swisseph as swe

from backend.config import (
    GRAHA_KEYS, GRAHA_SWE_IDS, RASHIS, RASHI_LORDS,
    EXALTATION_SIGNS, DEBILITATION_SIGNS, AYANAMSHA_MODE_LAHIRI
)
from backend.ramc_calc import compute_ramc
from backend.house_tables import get_placidus_cusps, normalize_degrees
from backend.divisional_charts import compute_all_divisional_charts
from backend.additional_houses import (
    compute_sripati_houses, compute_bhava_chalit, compute_chandra_kundli
)
from backend.upagrahas import compute_all_upagrahas, get_nakshatra_info
from backend.interpretations import generate_interpretation_report
from backend.vimshottari_dasha import compute_vimshottari_dasha
from backend.yogas import detect_all_yogas
from backend.dasha_predictions import generate_dasha_predictions


def calculate_full_kundli(
    name: str,
    gender: str,
    dob_str: str,      # YYYY-MM-DD
    tob_str: str,      # HH:MM or HH:MM:SS
    place: str,
    latitude: float,
    longitude: float,
    timezone_str: str,
    node_calc_mode: str = "mean"  # "mean" or "true"
) -> Dict[str, Any]:
    """
    Complete calculation pipeline ensuring mathematical and Jyotish integrity.
    """
    # 1. Parse date and time with historical timezone rules
    year, month, day = [int(x) for x in dob_str.split("-")]
    t_parts = [int(x) for x in tob_str.split(":")]
    hour = t_parts[0]
    minute = t_parts[1]
    second = t_parts[2] if len(t_parts) > 2 else 0
    
    # Resolve timezone
    tz = zoneinfo.ZoneInfo(timezone_str)
    local_dt = datetime(year, month, day, hour, minute, second, tzinfo=tz)
    
    # Convert to UTC
    utc_dt = local_dt.astimezone(zoneinfo.ZoneInfo("UTC"))
    utc_offset_seconds = local_dt.utcoffset().total_seconds()
    utc_offset_hours = utc_offset_seconds / 3600.0
    
    # Decimal UT hour
    ut_hour = utc_dt.hour + utc_dt.minute / 60.0 + (utc_dt.second + utc_dt.microsecond / 1e6) / 3600.0
    
    # 2. Compute Julian Day using Swiss Ephemeris
    jd_ut = swe.julday(utc_dt.year, utc_dt.month, utc_dt.day, ut_hour)
    
    # 3. Configure Swiss Ephemeris for Lahiri Sidereal mode
    # swe.SIDM_LAHIRI = 1
    swe.set_sid_mode(swe.SIDM_LAHIRI, 0, 0)
    ayanamsa_val = swe.get_ayanamsa_ut(jd_ut)
    
    # 4. Compute RAMC & Sidereal Time with specified corrections
    ramc_audit = compute_ramc(jd_ut, longitude, apply_custom_corrections=True)
    ramc_used = ramc_audit["ramc_deg_used"]
    
    # 5. Compute Placidus house cusps (Sayana -> Nirayana with Lahiri ayanamsha)
    house_cusps_data = get_placidus_cusps(jd_ut, latitude, longitude, ramc_used, ayanamsa_val)
    nirayana_cusps = house_cusps_data["nirayana_cusps"]
    ascendant_nirayana = house_cusps_data["ascendant_nirayana"]
    mc_nirayana = house_cusps_data["mc_nirayana"]
    
    # 6. Compute Sidereal planetary positions for 9 grahas
    planets_data = {}
    planets_nirayana_lons = {}
    
    node_swe_id = swe.TRUE_NODE if node_calc_mode == "true" else swe.MEAN_NODE
    
    for g_name in GRAHA_KEYS:
        if g_name == "Ketu":
            # Ketu is exactly 180° opposite Rahu
            rahu_lon = planets_nirayana_lons["Rahu"]
            nir_lon = normalize_degrees(rahu_lon + 180.0)
            trop_lon = normalize_degrees(planets_data["Rahu"]["tropical_longitude"] + 180.0)
            speed = -planets_data["Rahu"]["speed"]
            is_retro = True
        else:
            swe_id = node_swe_id if g_name == "Rahu" else GRAHA_SWE_IDS[g_name]
            # Calculate sidereal position
            sid_res, _ = swe.calc_ut(jd_ut, swe_id, swe.FLG_SIDEREAL | swe.FLG_SPEED)
            nir_lon = normalize_degrees(sid_res[0])
            speed = sid_res[3]
            is_retro = (speed < 0)
            
            # Also fetch tropical longitude for audit transparency
            trop_res, _ = swe.calc_ut(jd_ut, swe_id, swe.FLG_SPEED)
            trop_lon = normalize_degrees(trop_res[0])
            
        planets_nirayana_lons[g_name] = nir_lon
        
        # Determine Rashi, degree in sign, nakshatra, dignity
        r_idx = int(nir_lon // 30)
        deg_in_sign = nir_lon % 30.0
        r_name = RASHIS[r_idx]
        r_lord = RASHI_LORDS[r_idx]
        nak_info = get_nakshatra_info(nir_lon)
        
        # Calculate D1 house from Nirayana Ascendant (sign-based Jyotish house)
        asc_r_idx = int(ascendant_nirayana // 30)
        d1_house = ((r_idx - asc_r_idx) % 12) + 1
        
        # Calculate Placidus Bhava placement based on cusp boundaries
        placidus_bhava = 1
        for h in range(1, 13):
            c_start = nirayana_cusps[h]
            c_end = nirayana_cusps[1 if h == 12 else h + 1]
            span = (c_end - c_start) % 360.0
            pos = (nir_lon - c_start) % 360.0
            if 0.0 <= pos < span:
                placidus_bhava = h
                break
                
        # Dignity
        dignity = "Neutral"
        if r_idx == EXALTATION_SIGNS.get(g_name):
            dignity = "Exalted (Ucha)"
        elif r_idx == DEBILITATION_SIGNS.get(g_name):
            dignity = "Debilitated (Neecha)"
        elif r_lord == g_name:
            dignity = "Own Sign (Swakshetra)"
            
        planets_data[g_name] = {
            "name": g_name,
            "nirayana_longitude": round(nir_lon, 6),
            "tropical_longitude": round(trop_lon, 6),
            "rashi_index": r_idx,
            "rashi_name": r_name,
            "degree_in_rashi": round(deg_in_sign, 6),
            "nakshatra": nak_info["nakshatra"],
            "nakshatra_lord": nak_info["nakshatra_lord"],
            "pada": nak_info["pada"],
            "rashi_lord": r_lord,
            "is_retrograde": is_retro,
            "speed": round(speed, 6),
            "d1_house": d1_house,
            "placidus_bhava": placidus_bhava,
            "dignity": dignity
        }
        
    # 7. Additional House Systems: Sripati & Bhava Chalit
    sripati_res = compute_sripati_houses(ascendant_nirayana, mc_nirayana)
    bhava_chalit_res = compute_bhava_chalit(planets_nirayana_lons, sripati_res["bhava_sandhis"])
    
    # Augment planets with bhava chalit placement
    for p_name, b_info in bhava_chalit_res["placements"].items():
        planets_data[p_name]["bhava_chalit"] = b_info["bhava"]
        
    # 8. Chandra Kundli (Moon-centred chart)
    moon_lon = planets_nirayana_lons["Chandra"]
    chandra_res = compute_chandra_kundli(planets_nirayana_lons, moon_lon)
    
    # 9. All 9 Divisional Charts (D1, D2, D3, D7, D9, D10, D12, D30, D60)
    divisional_charts = compute_all_divisional_charts(planets_nirayana_lons, ascendant_nirayana)
    
    # 10. Traditional Upagrahas (10 points)
    # Determine sunrise/sunset or day/night status
    # Weekday: Sunday=0 ... Saturday=6
    weekday = (local_dt.weekday() + 1) % 7
    is_daytime = (6 <= local_dt.hour < 18)  # standard diurnal division
    sun_lon = planets_nirayana_lons["Surya"]
    upagrahas_data = compute_all_upagrahas(
        jd_ut, latitude, longitude, sun_lon, ascendant_nirayana, weekday, is_daytime
    )
    
    # 11. Integrated Astrological Interpretation Report (Mandatory 8 columns)
    report_rows = generate_interpretation_report(
        planets_data, nirayana_cusps, divisional_charts, chandra_res, upagrahas_data, bhava_chalit_res
    )

    # 11b. Vimshottari Dasha System (120-year Mahadasha + Antardasha + 5-7 year blocks)
    vimshottari_data = compute_vimshottari_dasha(moon_lon, local_dt)

    # 11c. Classical & Nabhasa Yogas
    asc_r_idx_for_yoga = int(ascendant_nirayana // 30)
    yogas_list = detect_all_yogas(planets_data, asc_r_idx_for_yoga)

    # 11d. Personalized 5-7 Year Predictive Analysis (using Dasha + Vargas + Upagrahas + Yogas)
    dasha_predictions = generate_dasha_predictions(
        planets_data, asc_r_idx_for_yoga, divisional_charts, upagrahas_data, vimshottari_data, yogas_list
    )
    
    # 12. Compile technical calculation metadata for audit trail
    calc_meta = {
        "engine": "Swiss Ephemeris (C-core binding v2.10.03)",
        "ut_datetime": utc_dt.strftime("%Y-%m-%d %H:%M:%S UTC"),
        "jd_ut": jd_ut,
        "ayanamsha_mode": AYANAMSHA_MODE_LAHIRI,
        "ayanamsha_deg": ayanamsa_val,
        "node_mode": node_calc_mode,
        "house_system": "Placidus (Sayana table reference with Nirayana conversion)",
        "house_source": house_cusps_data["source_label"],
        "coverage_status": house_cusps_data["coverage_status"],
        "fallback_used": house_cusps_data["fallback_used"]
    }
    
    asc_deg_in_sign = ascendant_nirayana % 30.0
    asc_r_idx = int(ascendant_nirayana // 30)
    asc_nak = get_nakshatra_info(ascendant_nirayana)
    
    ascendant_summary = {
        "nirayana_longitude": round(ascendant_nirayana, 6),
        "rashi_index": asc_r_idx,
        "rashi_name": RASHIS[asc_r_idx],
        "degree_in_rashi": round(asc_deg_in_sign, 6),
        "rashi_lord": RASHI_LORDS[asc_r_idx],
        "nakshatra": asc_nak["nakshatra"],
        "nakshatra_lord": asc_nak["nakshatra_lord"],
        "pada": asc_nak["pada"]
    }
    
    return {
        "birth_details": {
            "name": name,
            "gender": gender,
            "dob": dob_str,
            "tob": tob_str,
            "place": place,
            "latitude": latitude,
            "longitude": longitude,
            "timezone": timezone_str,
            "utc_offset_hours": utc_offset_hours
        },
        "calculation_metadata": calc_meta,
        "ramc_details": ramc_audit,
        "ascendant": ascendant_summary,
        "planets": planets_data,
        "house_cusps": house_cusps_data,
        "divisional_charts": divisional_charts,
        "sripati_houses": sripati_res,
        "bhava_chalit": bhava_chalit_res,
        "chandra_kundli": chandra_res,
        "upagrahas": upagrahas_data,
        "interpretation_report": report_rows,
        "vimshottari_dasha": vimshottari_data,
        "yogas": yogas_list,
        "dasha_predictions": dasha_predictions
    }
