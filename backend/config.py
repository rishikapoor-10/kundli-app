"""
Astrological & Astronomical Constants Configuration
Central repository for all required constants and calculation settings.
"""

# Swiss Ephemeris configuration
DEFAULT_EPHEMERIS_PATH = None  # None uses built-in Moshier / default ephemeris path

# Internal correction factor for Sidereal Time calculation (Mean Solar to Sidereal conversion)
# 1 mean solar day = 24h 03m 56.555s sidereal time = 1.002737909... sidereal time units
# Preserved exactly as requested: 1.002738
INTERNAL_CORRECTION_FACTOR = 1.002738

# Place correction factor (acceleration due to longitude from Greenwich / standard meridian)
# Expressed as hours of acceleration per degree of longitude (or traditional B.V. Raman / Jyotisha Bharati factor)
# 0.0001825 hours/deg = 0.657 seconds of sidereal acceleration per degree of longitude (approx 9.856s per 15 deg)
# Preserved exactly as requested: 0.0001825
PLACE_CORRECTION_FACTOR = 0.0001825

# Standard Ayanamsha: Lahiri (Chitrapaksha)
# Swiss Ephemeris constant SIDM_LAHIRI = 1
AYANAMSHA_MODE_LAHIRI = "Lahiri"

# Mean obliquity of ecliptic used in Kacha Tables of Houses
OBLIQUITY_KACHA_TABLES = 23.45  # 23°27'

# Traditional Graha Names mapping
GRAHA_KEYS = [
    "Surya",
    "Chandra",
    "Mangala",
    "Budha",
    "Guru",
    "Shukra",
    "Shani",
    "Rahu",
    "Ketu"
]

GRAHA_SWE_IDS = {
    "Surya": 0,    # swe.SUN
    "Chandra": 1,  # swe.MOON
    "Mangala": 4,  # swe.MARS
    "Budha": 2,    # swe.MERCURY
    "Guru": 5,     # swe.JUPITER
    "Shukra": 3,   # swe.VENUS
    "Shani": 6,    # swe.SATURN
    "Rahu": 10,    # swe.MEAN_NODE (or TRUE_NODE = 11)
}

# Rashi Names (1 to 12)
RASHIS = [
    "Mesha (Aries)",
    "Vrishabha (Taurus)",
    "Mithuna (Gemini)",
    "Karka (Cancer)",
    "Simha (Leo)",
    "Kanya (Virgo)",
    "Tula (Libra)",
    "Vrishchika (Scorpio)",
    "Dhanu (Sagittarius)",
    "Makara (Capricorn)",
    "Kumbha (Aquarius)",
    "Meena (Pisces)"
]

RASHI_LORDS = [
    "Mangala",  # Mesha
    "Shukra",   # Vrishabha
    "Budha",    # Mithuna
    "Chandra",  # Karka
    "Surya",    # Simha
    "Budha",    # Kanya
    "Shukra",   # Tula
    "Mangala",  # Vrishchika
    "Guru",     # Dhanu
    "Shani",    # Makara
    "Shani",    # Kumbha
    "Guru"      # Meena
]

# 27 Nakshatras and their Lords (Vimshottari order starting from Ketu)
NAKSHATRAS = [
    ("Ashwini", "Ketu"),
    ("Bharani", "Shukra"),
    ("Krittika", "Surya"),
    ("Rohini", "Chandra"),
    ("Mrigashira", "Mangala"),
    ("Ardra", "Rahu"),
    ("Punarvasu", "Guru"),
    ("Pushya", "Shani"),
    ("Ashlesha", "Budha"),
    ("Magha", "Ketu"),
    ("Purva Phalguni", "Shukra"),
    ("Uttara Phalguni", "Surya"),
    ("Hasta", "Chandra"),
    ("Chitra", "Mangala"),
    ("Swati", "Rahu"),
    ("Vishakha", "Guru"),
    ("Anuradha", "Shani"),
    ("Jyeshtha", "Budha"),
    ("Mula", "Ketu"),
    ("Purva Ashadha", "Shukra"),
    ("Uttara Ashadha", "Surya"),
    ("Shravana", "Chandra"),
    ("Dhanishta", "Mangala"),
    ("Shatabhisha", "Rahu"),
    ("Purva Bhadrapada", "Guru"),
    ("Uttara Bhadrapada", "Shani"),
    ("Revati", "Budha")
]

# Dignity tables (Exaltation, Debilitation, Moolatrikona, Own Sign)
EXALTATION_SIGNS = {
    "Surya": 0,    # Mesha (10°)
    "Chandra": 1,  # Vrishabha (3°)
    "Mangala": 9,  # Makara (28°)
    "Budha": 5,    # Kanya (15°)
    "Guru": 3,     # Karka (5°)
    "Shukra": 11,  # Meena (27°)
    "Shani": 6,    # Tula (20°)
    "Rahu": 1,     # Vrishabha (or Mithuna)
    "Ketu": 7      # Vrishchika (or Dhanu)
}

DEBILITATION_SIGNS = {
    "Surya": 6,    # Tula
    "Chandra": 7,  # Vrishchika
    "Mangala": 3,  # Karka
    "Budha": 11,   # Meena
    "Guru": 9,     # Makara
    "Shukra": 5,   # Kanya
    "Shani": 0,    # Mesha
    "Rahu": 7,     # Vrishchika
    "Ketu": 1      # Vrishabha
}
