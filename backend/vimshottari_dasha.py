"""
Vimshottari Dasha System Calculation Engine
Calculates:
- Exact birth Nakshatra and remaining balance of Mahadasha
- Full 120-year Mahadasha sequence with precise Gregorian start/end dates
- Antardasha (Bhukti) sub-periods for every Mahadasha
- Active Mahadasha & Antardasha for any given reference date
- 5-to-7 year predictive blocks mapped to active Dashas & Bhuktis
"""

from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional
from backend.config import NAKSHATRAS

# Vimshottari order and total years (sum = 120 years)
VIMSHOTTARI_ORDER = [
    ("Ketu", 7),
    ("Shukra", 20),
    ("Surya", 6),
    ("Chandra", 10),
    ("Mangala", 7),
    ("Rahu", 18),
    ("Guru", 16),
    ("Shani", 19),
    ("Budha", 17),
]

DASHA_YEARS = dict(VIMSHOTTARI_ORDER)
NAKSHATRA_SPAN_DEG = 360.0 / 27.0  # 13°20' = 13.333333...°
YEAR_DAYS = 365.2425  # Tropical/Gregorian mean year length


def _add_years(dt: datetime, years: float) -> datetime:
    return dt + timedelta(days=years * YEAR_DAYS)


def _format_date(dt: datetime) -> str:
    return dt.strftime("%Y-%m-%d")


def _lord_index(lord: str) -> int:
    for idx, (name, _) in enumerate(VIMSHOTTARI_ORDER):
        if name == lord:
            return idx
    return 0


def compute_vimshottari_dasha(
    moon_nirayana_deg: float,
    birth_dt: datetime,
    reference_dt: Optional[datetime] = None,
) -> Dict[str, Any]:
    """
    Compute the full Vimshottari Dasha tree (Mahadasha + Antardasha) from
    the sidereal Moon longitude and birth datetime.
    """
    if reference_dt is None:
        reference_dt = datetime.now()

    # Strip timezone info for uniform naive date comparisons
    b_dt = birth_dt.replace(tzinfo=None)
    ref_dt = reference_dt.replace(tzinfo=None)

    norm_moon = moon_nirayana_deg % 360.0
    nak_idx = int(norm_moon / NAKSHATRA_SPAN_DEG)
    if nak_idx >= 27:
        nak_idx = 26

    nak_name, start_lord = NAKSHATRAS[nak_idx]
    nak_start_deg = nak_idx * NAKSHATRA_SPAN_DEG
    elapsed_in_nak = norm_moon - nak_start_deg
    fraction_elapsed = elapsed_in_nak / NAKSHATRA_SPAN_DEG
    fraction_remaining = max(0.0, min(1.0, 1.0 - fraction_elapsed))

    start_lord_idx = _lord_index(start_lord)
    start_lord_total_years = DASHA_YEARS[start_lord]
    balance_years = start_lord_total_years * fraction_remaining

    # Generate 9 Mahadashas covering 120 years from birth
    mahadashas: List[Dict[str, Any]] = []
    cursor_dt = b_dt

    current_maha: Optional[Dict[str, Any]] = None
    current_antar: Optional[Dict[str, Any]] = None

    for i in range(9):
        idx = (start_lord_idx + i) % 9
        m_lord, m_full_years = VIMSHOTTARI_ORDER[idx]

        if i == 0:
            # First Mahadasha is back-calculated so Antardashas align cleanly
            m_virtual_start = _add_years(b_dt, -(m_full_years - balance_years))
            m_start = b_dt
            m_end = _add_years(b_dt, balance_years)
            m_duration = balance_years
        else:
            m_virtual_start = cursor_dt
            m_start = cursor_dt
            m_end = _add_years(cursor_dt, m_full_years)
            m_duration = float(m_full_years)

        # Build Antardashas (Bhuktis) inside this Mahadasha
        antardashas: List[Dict[str, Any]] = []
        a_cursor = m_virtual_start
        for j in range(9):
            a_idx = (idx + j) % 9
            a_lord, a_years_total = VIMSHOTTARI_ORDER[a_idx]
            a_dur_years = (m_full_years * a_years_total) / 120.0
            a_start = a_cursor
            a_end = _add_years(a_cursor, a_dur_years)
            a_cursor = a_end

            # Skip antardashas that ended completely before birth
            if a_end <= b_dt:
                continue

            eff_start = b_dt if a_start < b_dt else a_start
            is_active = eff_start <= ref_dt < a_end
            a_entry = {
                "mahadasha": m_lord,
                "antardasha": a_lord,
                "start_date": _format_date(eff_start),
                "end_date": _format_date(a_end),
                "duration_years": round((a_end - eff_start).days / YEAR_DAYS, 2),
                "is_current": is_active,
            }
            antardashas.append(a_entry)
            if is_active:
                current_antar = a_entry

        m_is_active = m_start <= ref_dt < m_end
        m_entry = {
            "lord": m_lord,
            "full_years": m_full_years,
            "duration_years": round(m_duration, 2),
            "start_date": _format_date(m_start),
            "end_date": _format_date(m_end),
            "is_current": m_is_active,
            "antardashas": antardashas,
        }
        mahadashas.append(m_entry)
        if m_is_active:
            current_maha = m_entry

        cursor_dt = m_end

    # Build 5-to-7 year predictive blocks starting from the current reference year
    blocks: List[Dict[str, Any]] = []
    block_start_year = ref_dt.year
    for b_idx in range(3):
        y_start = block_start_year + b_idx * 6
        y_end = y_start + 6
        b_start_dt = datetime(y_start, 1, 1)
        b_end_dt = datetime(y_end, 12, 31)

        overlapping_dashas: List[str] = []
        active_lords: List[str] = []
        for m in mahadashas:
            for a in m["antardashas"]:
                a_s = datetime.strptime(a["start_date"], "%Y-%m-%d")
                a_e = datetime.strptime(a["end_date"], "%Y-%m-%d")
                if a_s <= b_end_dt and a_e >= b_start_dt:
                    overlapping_dashas.append(f"{a['mahadasha']}-{a['antardasha']} ({a['start_date'][:4]}–{a['end_date'][:4]})")
                    if a["mahadasha"] not in active_lords:
                        active_lords.append(a["mahadasha"])
                    if a["antardasha"] not in active_lords:
                        active_lords.append(a["antardasha"])

        blocks.append({
            "label": f"{y_start}–{y_end}",
            "start_year": y_start,
            "end_year": y_end,
            "active_lords": active_lords,
            "dasha_sequence": overlapping_dashas,
        })

    return {
        "system": "Vimshottari Dasha (120-Year Sidereal Moon Cycle)",
        "birth_nakshatra": nak_name,
        "birth_nakshatra_lord": start_lord,
        "moon_longitude_deg": round(norm_moon, 4),
        "balance_at_birth_years": round(balance_years, 3),
        "reference_date": _format_date(ref_dt),
        "current_mahadasha": current_maha["lord"] if current_maha else None,
        "current_antardasha": current_antar["antardasha"] if current_antar else None,
        "current_period_range": (
            f"{current_antar['start_date']} to {current_antar['end_date']}"
            if current_antar else "N/A"
        ),
        "mahadashas": mahadashas,
        "predictive_blocks": blocks,
    }
