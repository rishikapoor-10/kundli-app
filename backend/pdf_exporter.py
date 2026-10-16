"""
PDF Report Generator for Nirayana Kundli & Vedic Astrology Analysis
Uses ReportLab to generate a publication-quality PDF containing:
1. Birth details and calculation parameters
2. Swiss Ephemeris metadata and RAMC audit
3. D1 Nirayana chart & Planetary positions table
4. All 12 Placidus Cusps (Sayana -> Nirayana with Lahiri Ayanamsha)
5. All 9 Divisional Charts (D1, D2, D3, D7, D9, D10, D12, D30, D60)
6. Additional House Charts: Sripati, Bhava Chalit, Chandra Kundli
7. Traditional Upagrahas table (10 points)
8. Mandatory 8-column House-wise Analysis with 'Recommendations / Remedies' as the last column.
"""

import io
from typing import Dict, Any, List
from reportlab.lib.pagesizes import letter, landscape
from reportlab.lib import colors
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, KeepTogether
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT


def generate_pdf_report(chart_data: Dict[str, Any]) -> bytes:
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=landscape(letter),
        leftMargin=36,
        rightMargin=36,
        topMargin=36,
        bottomMargin=36
    )
    
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=18,
        leading=22,
        textColor=colors.HexColor('#1E293B'),
        alignment=TA_CENTER
    )
    subtitle_style = ParagraphStyle(
        'DocSubTitle',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=11,
        leading=14,
        textColor=colors.HexColor('#0F766E'),
        alignment=TA_CENTER
    )
    heading_style = ParagraphStyle(
        'SectionHeading',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=13,
        leading=16,
        textColor=colors.HexColor('#1E293B'),
        spaceBefore=10,
        spaceAfter=6
    )
    body_style = ParagraphStyle(
        'Body',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=8,
        leading=10,
        textColor=colors.HexColor('#334155')
    )
    table_cell_style = ParagraphStyle(
        'TableCell',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=7,
        leading=9,
        textColor=colors.HexColor('#1E293B')
    )
    table_cell_bold = ParagraphStyle(
        'TableCellBold',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=7,
        leading=9,
        textColor=colors.HexColor('#0F172A')
    )
    
    elements = []
    
    # Header
    elements.append(Paragraph("NIRAYANA KUNDLI & VEDIC ASTROLOGICAL ANALYSIS", title_style))
    elements.append(Paragraph("Lahiri Ayanamsha • Placidus House Cusps • Swiss Ephemeris • Traditional Upagrahas", subtitle_style))
    elements.append(Spacer(1, 12))
    
    # 1. Birth Details & Calculation Audit
    birth = chart_data.get("birth_details", {})
    calc_meta = chart_data.get("calculation_metadata", {})
    ramc_info = chart_data.get("ramc_details", {})
    
    audit_data = [
        [
            Paragraph("<b>Native Name:</b> " + str(birth.get("name", "")), body_style),
            Paragraph("<b>Date of Birth:</b> " + str(birth.get("dob", "")), body_style),
            Paragraph("<b>Time of Birth:</b> " + str(birth.get("tob", "")) + " (Local)", body_style),
            Paragraph("<b>Gender:</b> " + str(birth.get("gender", "")), body_style)
        ],
        [
            Paragraph("<b>Place of Birth:</b> " + str(birth.get("place", "")), body_style),
            Paragraph("<b>Latitude:</b> " + f"{birth.get('latitude', 0.0):.4f}°", body_style),
            Paragraph("<b>Longitude:</b> " + f"{birth.get('longitude', 0.0):.4f}°", body_style),
            Paragraph("<b>Time Zone:</b> " + str(birth.get("timezone", "")) + f" (UTC {birth.get('utc_offset_hours', 0.0):+.2f}h)", body_style)
        ],
        [
            Paragraph("<b>UT Date/Time:</b> " + str(calc_meta.get("ut_datetime", "")), body_style),
            Paragraph("<b>Julian Day (UT):</b> " + f"{calc_meta.get('jd_ut', 0.0):.6f}", body_style),
            Paragraph("<b>Lahiri Ayanamsha:</b> " + f"{calc_meta.get('ayanamsha_deg', 0.0):.6f}°", body_style),
            Paragraph("<b>RAMC (Corrected):</b> " + f"{ramc_info.get('ramc_deg_corrected', 0.0):.4f}°", body_style)
        ],
        [
            Paragraph("<b>Ephemeris Engine:</b> " + str(calc_meta.get("engine", "Swiss Ephemeris")), body_style),
            Paragraph("<b>Internal Factor:</b> " + str(ramc_info.get("internal_correction_factor", "")), body_style),
            Paragraph("<b>Place Factor:</b> " + str(ramc_info.get("place_correction_factor", "")), body_style),
            Paragraph("<b>House Source:</b> " + str(calc_meta.get("house_source", "")), body_style)
        ]
    ]
    t_audit = Table(audit_data, colWidths=[180, 180, 180, 180])
    t_audit.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#F8FAFC')),
        ('BOX', (0, 0), (-1, -1), 0.5, colors.HexColor('#CBD5E1')),
        ('INNERGRID', (0, 0), (-1, -1), 0.25, colors.HexColor('#E2E8F0')),
        ('TOPPADDING', (0, 0), (-1, -1), 4),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
    ]))
    elements.append(t_audit)
    elements.append(Spacer(1, 10))
    
    # 2. Planetary Positions Table
    elements.append(Paragraph("1. Sidereal Planetary Positions (Nirayana — Lahiri)", heading_style))
    planets = chart_data.get("planets", {})
    p_headers = ["Graha", "Nirayana Lon", "Rashi", "Deg in Sign", "Nakshatra (Pada)", "Lord", "Speed/Status", "D1 House", "Bhava Chalit"]
    p_rows = [[Paragraph(h, table_cell_bold) for h in p_headers]]
    
    for p_name, p in planets.items():
        deg_dms = f"{int(p['degree_in_rashi'])}° {int((p['degree_in_rashi']%1)*60)}'"
        p_rows.append([
            Paragraph(f"<b>{p_name}</b>", table_cell_style),
            Paragraph(f"{p['nirayana_longitude']:.4f}°", table_cell_style),
            Paragraph(p['rashi_name'], table_cell_style),
            Paragraph(deg_dms, table_cell_style),
            Paragraph(f"{p['nakshatra']} ({p['pada']})", table_cell_style),
            Paragraph(p['rashi_lord'], table_cell_style),
            Paragraph("Retrograde" if p.get('is_retrograde') else "Direct", table_cell_style),
            Paragraph(f"House {p.get('d1_house', '-')}", table_cell_style),
            Paragraph(f"Bhava {p.get('bhava_chalit', '-')}", table_cell_style)
        ])
    t_planets = Table(p_rows, colWidths=[65, 75, 110, 65, 105, 75, 75, 65, 85])
    t_planets.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#E2E8F0')),
        ('BOX', (0, 0), (-1, -1), 0.5, colors.HexColor('#94A3B8')),
        ('INNERGRID', (0, 0), (-1, -1), 0.25, colors.HexColor('#CBD5E1')),
        ('TOPPADDING', (0, 0), (-1, -1), 3),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 3),
    ]))
    elements.append(t_planets)
    elements.append(Spacer(1, 10))
    
    # 3. Placidus Cusps Table
    elements.append(Paragraph("2. Placidus House Cusps (Sayana to Nirayana Conversion)", heading_style))
    cusps_data = chart_data.get("house_cusps", {})
    sayana_c = cusps_data.get("sayana_cusps", {})
    nirayana_c = cusps_data.get("nirayana_cusps", {})
    c_headers = ["House", "Sayana Cusp (Tropical)", "Lahiri Ayanamsha", "Nirayana Cusp (Sidereal)", "Sign & Degree", "Derivation Rule"]
    c_rows = [[Paragraph(h, table_cell_bold) for h in c_headers]]
    
    derivation_rules = {
        1: "Ascendant (East Horizon)",
        2: "Tabulated 2nd Cusp",
        3: "Tabulated 3rd Cusp",
        4: "IC (MC + 180°)",
        5: "11th Cusp + 180°",
        6: "12th Cusp + 180°",
        7: "Descendant (Asc + 180°)",
        8: "2nd Cusp + 180°",
        9: "3rd Cusp + 180°",
        10: "MC (Medium Coeli)",
        11: "Tabulated 11th Cusp",
        12: "Tabulated 12th Cusp"
    }
    
    for h in range(1, 13):
        say = sayana_c.get(str(h), sayana_c.get(h, 0.0))
        nir = nirayana_c.get(str(h), nirayana_c.get(h, 0.0))
        sign_idx = int(nir // 30)
        from backend.config import RASHIS
        r_name = RASHIS[sign_idx]
        deg_in_s = nir % 30.0
        c_rows.append([
            Paragraph(f"<b>House {h}</b>", table_cell_style),
            Paragraph(f"{say:.4f}°", table_cell_style),
            Paragraph(f"-{calc_meta.get('ayanamsha_deg', 0.0):.4f}°", table_cell_style),
            Paragraph(f"<b>{nir:.4f}°</b>", table_cell_style),
            Paragraph(f"{r_name} {deg_in_s:.2f}°", table_cell_style),
            Paragraph(derivation_rules.get(h, ""), table_cell_style)
        ])
    t_cusps = Table(c_rows, colWidths=[60, 130, 110, 130, 150, 140])
    t_cusps.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#E2E8F0')),
        ('BOX', (0, 0), (-1, -1), 0.5, colors.HexColor('#94A3B8')),
        ('INNERGRID', (0, 0), (-1, -1), 0.25, colors.HexColor('#CBD5E1')),
        ('TOPPADDING', (0, 0), (-1, -1), 2),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 2),
    ]))
    elements.append(t_cusps)
    
    elements.append(PageBreak())
    
    # 4. Traditional Upagrahas Table
    elements.append(Paragraph("3. Traditional Upagrahas & Auxiliary Points (10 Points)", heading_style))
    upagrahas = chart_data.get("upagrahas", {})
    u_headers = ["Upagraha", "Longitude", "Rashi", "Deg in Sign", "Nakshatra", "House", "Calculation Formula", "Traditional Significance"]
    u_rows = [[Paragraph(h, table_cell_bold) for h in u_headers]]
    for u_name, u in upagrahas.items():
        u_rows.append([
            Paragraph(f"<b>{u_name}</b>", table_cell_style),
            Paragraph(f"{u['longitude']:.2f}°", table_cell_style),
            Paragraph(u['rashi_name'], table_cell_style),
            Paragraph(f"{u['degree_in_rashi']:.2f}°", table_cell_style),
            Paragraph(f"{u['nakshatra']} ({u['pada']})", table_cell_style),
            Paragraph(f"House {u['house']}", table_cell_style),
            Paragraph(u['formula'], table_cell_style),
            Paragraph(u['significance'], table_cell_style)
        ])
    t_upa = Table(u_rows, colWidths=[70, 55, 90, 55, 85, 45, 140, 180])
    t_upa.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#E2E8F0')),
        ('BOX', (0, 0), (-1, -1), 0.5, colors.HexColor('#94A3B8')),
        ('INNERGRID', (0, 0), (-1, -1), 0.25, colors.HexColor('#CBD5E1')),
        ('TOPPADDING', (0, 0), (-1, -1), 2),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 2),
    ]))
    elements.append(t_upa)
    elements.append(Spacer(1, 10))
    
    # 5. Additional House Systems: Sripati & Chandra Kundli Summary
    elements.append(Paragraph("4. Additional House Systems (Shri Pati Paddhati, Bhava Chalit & Chandra Kundli)", heading_style))
    sripati = chart_data.get("sripati_houses", {})
    chandra = chart_data.get("chandra_kundli", {})
    
    sripati_madhyas = sripati.get("bhava_madhyas", {})
    s_summary = "<b>Sripati Bhava Madhyas:</b> " + ", ".join([f"H{h}: {sripati_madhyas.get(str(h), sripati_madhyas.get(h, 0.0)):.1f}°" for h in range(1, 13)])
    elements.append(Paragraph(s_summary, body_style))
    elements.append(Spacer(1, 4))
    c_summary = f"<b>Chandra Kundli Reference:</b> Chandra Lagna at {chandra.get('chandra_lagna_deg', 0.0):.2f}° in {RASHIS[chandra.get('moon_rashi_index', 0)]}."
    elements.append(Paragraph(c_summary, body_style))
    
    elements.append(PageBreak())
    
    # 6. Integrated Analysis & Remedies Table (MANDATORY 8 COLUMNS, REMEDIES AS FINAL COLUMN)
    elements.append(Paragraph("5. Integrated House-Wise Analysis & Practical Remedies", heading_style))
    elements.append(Paragraph("Strict Parashari synthesis across D1, D9 Navamsa, Chandra Kundli, Relevant Divisional Charts, and Upagrahas.", subtitle_style))
    elements.append(Spacer(1, 6))
    
    rep_rows = chart_data.get("interpretation_report", [])
    rep_headers = [
        "1. Life Area / House",
        "2. D1 Analysis",
        "3. D9 Supporting",
        "4. Chandra Analysis",
        "5. Relevant Varga",
        "6. Upagraha Impact",
        "7. Overall Reading",
        "8. Recommendations / Remedies"
    ]
    rep_table_rows = [[Paragraph(h, table_cell_bold) for h in rep_headers]]
    
    # Column widths totaling ~720 (fits landscape letter 792 - 72 = 720)
    col_widths = [75, 95, 80, 80, 75, 85, 150, 155]
    
    for row in rep_rows:
        rep_table_rows.append([
            Paragraph(f"<b>{row['life_area']}</b>", table_cell_style),
            Paragraph(row['d1_analysis'], table_cell_style),
            Paragraph(row['d9_supporting_analysis'], table_cell_style),
            Paragraph(row['chandra_analysis'], table_cell_style),
            Paragraph(row['relevant_divisional_chart'], table_cell_style),
            Paragraph(row['upagraha_impact'], table_cell_style),
            Paragraph(row['overall_interpretation'], table_cell_style),
            Paragraph(f"<b>{row['recommendations_remedies']}</b>", table_cell_style)
        ])
        
    t_report = Table(rep_table_rows, colWidths=col_widths, repeatRows=1)
    t_report.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#0F172A')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('BOX', (0, 0), (-1, -1), 0.5, colors.HexColor('#475569')),
        ('INNERGRID', (0, 0), (-1, -1), 0.25, colors.HexColor('#CBD5E1')),
        ('TOPPADDING', (0, 0), (-1, -1), 3),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 3),
        ('BACKGROUND', (7, 1), (7, -1), colors.HexColor('#FEFCE8')),  # Highlight Remedies column gently in soft amber
    ]))
    elements.append(t_report)
    
    doc.build(elements)
    buffer.seek(0)
    return buffer.getvalue()
