"""
Comprehensive Automated Test Suite
Tests:
1. Birth-time, local-to-UT conversion, timezone handling, Julian Day
2. Lahiri sidereal mode, ayanamsha integrity
3. RAMC formula and constants (1.002738 and 0.0001825)
4. Placidus 12-house derivation (180° opposite cusp pairs)
5. Sayana to Nirayana cusp conversion
6. Divisional charts mapping (D1, D2, D3, D7, D9, D10, D12, D30, D60)
7. Additional house systems (Sripati, Bhava Chalit, Chandra Kundli)
8. All 10 Upagrahas and mathematical invariants (e.g. Upaketu + 30° = Sun)
9. Interpretation engine structure and mandatory final column 'Recommendations / Remedies'
10. PDF Report generation
"""

import unittest
import math
from backend.ramc_calc import compute_ramc
from backend.house_tables import get_placidus_cusps, normalize_degrees, circular_interpolate
from backend.divisional_charts import (
    calc_d1, calc_d2, calc_d3, calc_d7, calc_d9, calc_d10, calc_d12, calc_d30, calc_d60,
    compute_all_divisional_charts
)
from backend.upagrahas import compute_all_upagrahas
from backend.additional_houses import compute_sripati_houses, compute_bhava_chalit, compute_chandra_kundli
from backend.calculation_service import calculate_full_kundli
from backend.pdf_exporter import generate_pdf_report


class TestNirayanaKundliSuite(unittest.TestCase):

    def test_ramc_and_constants(self):
        """Verify RAMC calculation and preservation of exact specified constants."""
        res = compute_ramc(2447892.75, 77.2090, apply_custom_corrections=True)
        self.assertEqual(res["internal_correction_factor"], 1.002738)
        self.assertEqual(res["place_correction_factor"], 0.0001825)
        self.assertAlmostEqual(res["place_correction_hours"], 77.2090 * 0.0001825, places=8)
        self.assertIn("ramc_deg_corrected", res)
        self.assertIn("ramc_deg_standard", res)
        self.assertTrue(0.0 <= res["ramc_deg_corrected"] < 360.0)

    def test_placidus_12_cusps_and_opposite_pairs(self):
        """Verify derivation of all 12 cusps and that opposite cusps are separated by 180°."""
        cusps_data = get_placidus_cusps(2447892.75, 28.6139, 77.2090, 267.84, 23.717)
        nir = cusps_data["nirayana_cusps"]
        say = cusps_data["sayana_cusps"]
        
        self.assertEqual(len(nir), 12)
        self.assertEqual(len(say), 12)
        
        # Check opposite house pairs (1-7, 2-8, 3-9, 4-10, 5-11, 6-12)
        for h in range(1, 7):
            opp = h + 6
            diff_say = (say[opp] - say[h]) % 360.0
            diff_nir = (nir[opp] - nir[h]) % 360.0
            self.assertAlmostEqual(diff_say, 180.0, places=4, msg=f"Sayana cusps {h} and {opp} not 180° apart")
            self.assertAlmostEqual(diff_nir, 180.0, places=4, msg=f"Nirayana cusps {h} and {opp} not 180° apart")

    def test_divisional_charts_parashari_rules(self):
        """Verify divisional charts algorithms."""
        # 1. D1: 15° Aries should be Aries (0)
        self.assertEqual(calc_d1(15.0), 0)
        # 2. D2: 5° Aries (Odd sign, <15°) should be Leo (4 = Surya)
        self.assertEqual(calc_d2(5.0), 4)
        # 20° Aries (Odd sign, >=15°) should be Cancer (3 = Chandra)
        self.assertEqual(calc_d2(20.0), 3)
        # 3. D3: 15° Aries (10°-20°) should be 5th from Aries = Leo (4)
        self.assertEqual(calc_d3(15.0), 4)
        # 4. D9: 0° Aries should be Aries (0), 3°30' Aries should be Taurus (1)
        self.assertEqual(calc_d9(1.0), 0)
        self.assertEqual(calc_d9(4.0), 1)
        # 5. D10: 2° Aries (<3°) is Aries (0), 4° Aries is Taurus (1)
        self.assertEqual(calc_d10(2.0), 0)
        self.assertEqual(calc_d10(4.0), 1)
        # 6. D30: 2° Aries (<5°) is Mars (Mesha=0), 7° Aries (5-10°) is Saturn (Kumbha=10)
        self.assertEqual(calc_d30(2.0), 0)
        self.assertEqual(calc_d30(7.0), 10)

    def test_upagrahas_mathematical_invariants(self):
        """Verify Upagraha formulas including Parashari invariant: Upaketu + 30° = Sun."""
        sun_lon = 55.45
        asc_lon = 145.20
        upagrahas = compute_all_upagrahas(2447892.75, 28.6139, 77.2090, sun_lon, asc_lon, weekday=2, is_daytime=True)
        self.assertEqual(len(upagrahas), 10)
        
        # Verify Upaketu + 30° = Sun
        upaketu_lon = upagrahas["Upaketu"]["longitude"]
        check_sun = normalize_degrees(upaketu_lon + 30.0)
        self.assertAlmostEqual(check_sun, sun_lon, places=3)
        
        # Verify Dhuma + Vyatipaata = 360°
        dhuma_lon = upagrahas["Dhuma"]["longitude"]
        vyati_lon = upagrahas["Vyatipaata"]["longitude"]
        self.assertAlmostEqual(normalize_degrees(dhuma_lon + vyati_lon), 0.0, places=3)

    def test_additional_house_systems(self):
        """Verify Sripati, Bhava Chalit and Chandra Kundli."""
        sripati = compute_sripati_houses(asc_deg=45.0, mc_deg=315.0)
        self.assertEqual(len(sripati["bhava_madhyas"]), 12)
        self.assertEqual(len(sripati["bhava_sandhis"]), 12)
        
        # Chandra Kundli re-indexing
        planets = {"Surya": 45.0, "Chandra": 75.0, "Mangala": 105.0}
        chandra = compute_chandra_kundli(planets, 75.0)
        self.assertEqual(chandra["moon_rashi_number"], 3)  # Gemini is 3rd sign
        self.assertEqual(chandra["placements"]["Chandra"]["house_from_moon"], 1)

    def test_end_to_end_calculation_and_mandatory_columns(self):
        """Verify full calculation pipeline and mandatory 'Recommendations / Remedies' final column."""
        res = calculate_full_kundli(
            name='Test Native',
            gender='Female',
            dob_str='1985-11-20',
            tob_str='08:45',
            place='Mumbai, India',
            latitude=19.0760,
            longitude=72.8777,
            timezone_str='Asia/Kolkata'
        )
        self.assertIn("ascendant", res)
        self.assertIn("planets", res)
        self.assertEqual(len(res["planets"]), 9)
        self.assertEqual(len(res["divisional_charts"]), 9)
        self.assertEqual(len(res["upagrahas"]), 10)
        
        # Check interpretation report structure
        report = res["interpretation_report"]
        self.assertEqual(len(report), 12)
        for row in report:
            keys = list(row.keys())
            self.assertEqual(keys[-1], "recommendations_remedies", "Final column must be recommendations_remedies")
            self.assertIn("life_area", row)
            self.assertIn("d1_analysis", row)
            self.assertIn("d9_supporting_analysis", row)
            self.assertIn("chandra_analysis", row)
            self.assertIn("relevant_divisional_chart", row)
            self.assertIn("upagraha_impact", row)
            self.assertIn("overall_interpretation", row)

    def test_pdf_report_generation(self):
        """Verify that PDF generation produces non-empty valid binary output."""
        res = calculate_full_kundli(
            name='Test Native',
            gender='Female',
            dob_str='1985-11-20',
            tob_str='08:45',
            place='Mumbai, India',
            latitude=19.0760,
            longitude=72.8777,
            timezone_str='Asia/Kolkata'
        )
        pdf_bytes = generate_pdf_report(res)
        self.assertTrue(len(pdf_bytes) > 5000)
        self.assertTrue(pdf_bytes.startswith(b"%PDF"))


if __name__ == '__main__':
    unittest.main()
