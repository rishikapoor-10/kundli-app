"""
FastAPI Server & REST API for Nirayana Kundli Application
Endpoints:
- POST /api/calculate : Calculate full chart, cusps, divisionals, upagrahas, interpretation
- POST /api/export-pdf : Generate publication-grade PDF report
- GET  /api/export-csv : Export planetary positions & cusps as CSV
- GET  /api/health : Health check
- Static file serving for single-page web UI
"""

import io
import csv
from typing import Optional
from fastapi import FastAPI, HTTPException, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

from backend.calculation_service import calculate_full_kundli
from backend.pdf_exporter import generate_pdf_report
from backend.geocoder import lookup_city


app = FastAPI(
    title="Nirayana Kundli & Vedic Astrology Calculation API",
    description="High-precision sidereal calculations using Swiss Ephemeris, Lahiri Ayanamsha, and Placidus Cusps.",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class BirthDetailsInput(BaseModel):
    name: str = Field(..., example="Aarav Sharma")
    gender: str = Field("Not Specified", example="Male")
    dob: str = Field(..., example="1990-05-15")  # YYYY-MM-DD
    tob: str = Field(..., example="14:30")       # HH:MM or HH:MM:SS
    place: str = Field(..., example="New Delhi, India")
    latitude: float = Field(..., ge=-90.0, le=90.0, example=28.6139)
    longitude: float = Field(..., ge=-180.0, le=180.0, example=77.2090)
    timezone: str = Field("Asia/Kolkata", example="Asia/Kolkata")
    node_mode: str = Field("mean", example="mean")


# In-memory session store for current calculated chart
CURRENT_CHART_CACHE = {}


@app.post("/api/calculate")
def calculate_chart(input_data: BirthDetailsInput):
    try:
        chart_result = calculate_full_kundli(
            name=input_data.name,
            gender=input_data.gender,
            dob_str=input_data.dob,
            tob_str=input_data.tob,
            place=input_data.place,
            latitude=input_data.latitude,
            longitude=input_data.longitude,
            timezone_str=input_data.timezone,
            node_calc_mode=input_data.node_mode
        )
        CURRENT_CHART_CACHE["latest"] = chart_result
        return {
            "status": "success",
            "data": chart_result
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Calculation error: {str(e)}")


@app.post("/api/export-pdf")
def export_pdf(input_data: Optional[BirthDetailsInput] = None):
    try:
        chart = None
        if input_data:
            chart = calculate_full_kundli(
                name=input_data.name,
                gender=input_data.gender,
                dob_str=input_data.dob,
                tob_str=input_data.tob,
                place=input_data.place,
                latitude=input_data.latitude,
                longitude=input_data.longitude,
                timezone_str=input_data.timezone,
                node_calc_mode=input_data.node_mode
            )
        elif "latest" in CURRENT_CHART_CACHE:
            chart = CURRENT_CHART_CACHE["latest"]
        else:
            raise HTTPException(status_code=400, detail="No calculation session available. Please calculate first.")

        pdf_bytes = generate_pdf_report(chart)
        filename = f"Kundli_{chart['birth_details']['name'].replace(' ', '_')}.pdf"
        
        return Response(
            content=pdf_bytes,
            media_type="application/pdf",
            headers={"Content-Disposition": f"attachment; filename={filename}"}
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"PDF generation failed: {str(e)}")


@app.get("/api/export-csv")
def export_csv():
    if "latest" not in CURRENT_CHART_CACHE:
        raise HTTPException(status_code=400, detail="No calculation session available.")
        
    chart = CURRENT_CHART_CACHE["latest"]
    output = io.StringIO()
    writer = csv.writer(output)
    
    # 1. Planetary Positions CSV
    writer.writerow(["Section", "Planetary Positions (Nirayana Sidereal)"])
    writer.writerow(["Graha", "Nirayana Longitude", "Rashi", "Deg in Sign", "Nakshatra", "Pada", "Lord", "Retrograde", "D1 House", "Bhava Chalit"])
    for name, p in chart["planets"].items():
        writer.writerow([
            name,
            f"{p['nirayana_longitude']:.4f}",
            p['rashi_name'],
            f"{p['degree_in_rashi']:.4f}",
            p['nakshatra'],
            p['pada'],
            p['rashi_lord'],
            "Yes" if p.get("is_retrograde") else "No",
            p.get("d1_house", "-"),
            p.get("bhava_chalit", "-")
        ])
        
    writer.writerow([])
    # 2. House Cusps CSV
    writer.writerow(["Section", "Placidus House Cusps (Sayana and Nirayana)"])
    writer.writerow(["House", "Sayana Cusp (Tropical)", "Lahiri Ayanamsha", "Nirayana Cusp (Sidereal)"])
    sayana_c = chart["house_cusps"]["sayana_cusps"]
    nirayana_c = chart["house_cusps"]["nirayana_cusps"]
    ayan = chart["calculation_metadata"]["ayanamsha_deg"]
    for h in range(1, 13):
        writer.writerow([
            h,
            f"{sayana_c.get(h, sayana_c.get(str(h), 0.0)):.4f}",
            f"{ayan:.4f}",
            f"{nirayana_c.get(h, nirayana_c.get(str(h), 0.0)):.4f}"
        ])
        
    writer.writerow([])
    # 3. Upagrahas CSV
    writer.writerow(["Section", "Traditional Upagrahas & Auxiliary Points"])
    writer.writerow(["Upagraha", "Longitude", "Rashi", "Deg in Sign", "Nakshatra", "Pada", "House", "Formula"])
    for name, u in chart["upagrahas"].items():
        writer.writerow([
            name,
            f"{u['longitude']:.4f}",
            u['rashi_name'],
            f"{u['degree_in_rashi']:.4f}",
            u['nakshatra'],
            u['pada'],
            u['house'],
            u['formula']
        ])
        
    return Response(
        content=output.getvalue(),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=kundli_data.csv"}
    )


@app.get("/api/geocode")
def geocode_city(q: str):
    result = lookup_city(q)
    if not result:
        raise HTTPException(status_code=404, detail=f"Could not find coordinates for '{q}'.")
    return {"status": "success", "data": result}


@app.get("/api/health")
def health_check():
    import swisseph as swe
    return {
        "status": "healthy",
        "swisseph_version": swe.version,
        "calculation_constants": {
            "internal_correction_factor": 1.002738,
            "place_correction_factor": 0.0001825,
            "ayanamsha": "Lahiri"
        }
    }


# Mount static directory for frontend
app.mount("/", StaticFiles(directory="static", html=True), name="static")
