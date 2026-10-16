# Nirayana Kundli & Vedic Astrology Calculation Suite

A fully functional, mathematically verified web application for generating and analysing a **Nirayana Kundli using Lahiri Ayanamsha and Placidus house calculations**, supported by Swiss Ephemeris and the Rajesh R. Kacha Tables of Houses.

---

## Features

- **Central Astronomical Engine**: Built on Swiss Ephemeris C-core (`pyswisseph` v2.10) ensuring real ephemeris accuracy.
- **Strict Nirayana Sidereal Zodiac**: Exact Lahiri Ayanamsha (`SIDM_LAHIRI`).
- **RAMC Calculation & Corrections**:
  - Internal correction factor: `1.002738`
  - Place correction: `0.0001825` h/deg
- **Placidus House Pipeline**:
  - Incorporates Rajesh R. Kacha *Tables of Houses* (Parts 1 & 2, Lat 00° to 66° N).
  - Explicit conversion from Sayana (Tropical) to Nirayana (Sidereal) subtracting Lahiri Ayanamsha exactly once.
  - Generates all 12 cusps (10=MC, 11, 12, 1=Asc, 2, 3, and opposite pairs 4, 5, 6, 7, 8, 9).
- **Parashari Divisional Charts (Vargas)**:
  - Generates D1 (Rashi), D2 (Hora), D3 (Drekkana), D7 (Saptamsa), D9 (Navamsa), D10 (Dasamsa), D12 (Dwadasamsa), D30 (Trimsamsa), and D60 (Shashtiamsa).
- **Additional House Systems**:
  - Shri Pati Paddhati (Sripati Bhava Madhyas & Sandhis)
  - Bhava Chalit
  - Chandra Kundli (Moon Chart)
- **10 Traditional Upagrahas & Auxiliary Points**:
  - Dhuma, Vyatipaata, Parivesha, Indrachaapa, Upaketu, Kaala, Mrityu, Arthaprahaara, Maandi, and Gulika.
- **Integrated 8-Column Interpretive Engine**:
  - 12-house analysis with mandatory last column: **`Recommendations / Remedies`**.
- **Interactive Visualizations**:
  - Dynamic SVG charts for both North Indian (diamond) and South Indian (box) styles.
- **Reporting & Exports**:
  - Publication-quality landscape PDF report generated via ReportLab.
  - CSV export for all planetary coordinates, cusps, and upagrahas.

---

## Directory Structure

```
nirayana-kundli-app/
├── backend/
│   ├── app.py                  # FastAPI REST API & static file server
│   ├── calculation_service.py  # Central calculation pipeline orchestrator
│   ├── config.py               # Constants, grahas, rashis, and parameters
│   ├── ramc_calc.py            # RAMC and sidereal time calculations
│   ├── house_tables.py         # Kacha Tables Placidus cusps & Sayana->Nirayana
│   ├── divisional_charts.py    # D1, D2, D3, D7, D9, D10, D12, D30, D60 engine
│   ├── additional_houses.py    # Sripati, Bhava Chalit, and Chandra Kundli
│   ├── upagrahas.py            # 10 traditional Upagrahas & auxiliary points
│   ├── interpretations.py      # 8-column Parashari interpretation & remedies
│   └── pdf_exporter.py         # ReportLab PDF report generation
├── static/
│   ├── index.html              # Responsive single-page web UI
│   └── app.js                  # Frontend controller & SVG chart visualizer
├── tests/
│   └── test_calculations.py    # Automated unit and integration test suite
├── data/                       # Generated reports and exports
├── TECHNICAL_NOTES.md          # In-depth mathematical equations and audits
└── README.md
```

---

## Installation & Setup

### Prerequisites
- Python 3.10+
- `pip`

### Install Dependencies
```bash
pip install pyswisseph fastapi uvicorn pydantic reportlab
```

### Run Automated Tests
```bash
python3 -m unittest discover tests
```

### Start Application Server
```bash
python3 -m uvicorn backend.app:app --host 127.0.0.1 --port 8000
```
Open your browser at `http://127.0.0.1:8000`.
