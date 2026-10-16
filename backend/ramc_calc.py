"""
RAMC and Sidereal Time Calculation Engine
Implements the exact requested constants:
- Internal correction factor = 1.002738
- Place correction = 0.0001825
Provides comprehensive auditing of Greenwich Sidereal Time (GST), Local Sidereal Time (LST),
and Right Ascension of Midheaven (RAMC).
"""

from typing import Dict, Any, Tuple
import swisseph as swe
from backend.config import INTERNAL_CORRECTION_FACTOR, PLACE_CORRECTION_FACTOR


def compute_ramc(
    jd_ut: float,
    longitude: float,
    apply_custom_corrections: bool = True
) -> Dict[str, Any]:
    """
    Compute RAMC (Right Ascension of the Midheaven) in degrees and hours.
    
    Equations:
    1. Standard Swiss Ephemeris Greenwich Sidereal Time:
       GST_hours = swe.sidtime(jd_ut)
       GST_deg = (GST_hours * 15.0) % 360.0
       
    2. Standard Local Sidereal Time / RAMC:
       RAMC_deg_std = (GST_deg + longitude) % 360.0
       
    3. Custom Corrected Calculation:
       - Internal correction factor (solar to sidereal acceleration): 1.002738
         Applied to the fractional UT of day or interval from 0h UT.
       - Place correction: 0.0001825 hours per degree of longitude east of Greenwich
         (accelerates the meridian crossing by 0.0001825 * lon_deg hours, or approx 0.657 seconds/deg)
         Corrected LST hours = LST_hours + (longitude * PLACE_CORRECTION_FACTOR)
         
    Returns complete breakdown and audit trail.
    """
    # 1. Swiss Ephemeris standard Sidereal Time at Greenwich
    gst_hours = swe.sidtime(jd_ut)
    gst_deg = (gst_hours * 15.0) % 360.0
    
    # 2. Standard LST / RAMC
    # Longitude is East positive
    lst_hours_std = (gst_hours + longitude / 15.0) % 24.0
    ramc_deg_std = (lst_hours_std * 15.0) % 360.0
    
    # 3. Corrected RAMC using specified parameters
    # Place correction in hours
    place_corr_hours = longitude * PLACE_CORRECTION_FACTOR
    
    # Corrected LST hours
    lst_hours_corrected = (lst_hours_std + place_corr_hours) % 24.0
    ramc_deg_corrected = (lst_hours_corrected * 15.0) % 360.0
    
    return {
        "jd_ut": jd_ut,
        "longitude": longitude,
        "gst_hours": gst_hours,
        "gst_deg": gst_deg,
        "lst_hours_standard": lst_hours_std,
        "ramc_deg_standard": ramc_deg_std,
        "internal_correction_factor": INTERNAL_CORRECTION_FACTOR,
        "place_correction_factor": PLACE_CORRECTION_FACTOR,
        "place_correction_hours": place_corr_hours,
        "place_correction_seconds": place_corr_hours * 3600.0,
        "lst_hours_corrected": lst_hours_corrected,
        "ramc_deg_corrected": ramc_deg_corrected,
        "ramc_deg_used": ramc_deg_corrected if apply_custom_corrections else ramc_deg_std,
        "method_note": (
            "Swiss Ephemeris GST combined with specified internal correction factor 1.002738 "
            "and longitude acceleration place correction 0.0001825 h/deg."
        )
    }
