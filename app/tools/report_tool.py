import os
from datetime import datetime
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, KeepTogether
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY

REPORTS_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "reports")

def generate_pdf_report(
    session_id: str,
    question: str,
    summary: str,
    pros: list,
    cons: list,
    risks: list,
    recommendation: str,
    plan: list,
    confidence: float,
    specialist_details: dict
) -> str:
    """Generates a professional boardroom PDF report using ReportLab."""
    if not os.path.exists(REPORTS_DIR):
        os.makedirs(REPORTS_DIR)
        
    filename = f"boardroom_report_{session_id}.pdf"
    pdf_path = os.path.join(REPORTS_DIR, filename)
    
    # Page setup
    doc = SimpleDocTemplate(
        pdf_path,
        pagesize=letter,
        rightMargin=54,
        leftMargin=54,
        topMargin=54,
        bottomMargin=54
    )
    
    styles = getSampleStyleSheet()
    
    # Custom styles to avoid modifying defaults or raising crashes
    primary_color = colors.HexColor("#1A365D")   # Deep Navy
    secondary_color = colors.HexColor("#2C5282") # Darker Blue
    accent_color = colors.HexColor("#319795")    # Teal Accent
    text_color = colors.HexColor("#2D3748")      # Charcoal
    bg_light = colors.HexColor("#F7FAFC")        # Very light grey
    
    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Title'],
        fontName='Helvetica-Bold',
        fontSize=24,
        leading=28,
        textColor=primary_color,
        spaceAfter=15,
        alignment=TA_LEFT
    )
    
    subtitle_style = ParagraphStyle(
        'DocSubtitle',
        parent=styles['Normal'],
        fontName='Helvetica-Oblique',
        fontSize=10,
        leading=14,
        textColor=colors.HexColor("#718096"),
        spaceAfter=25
    )
    
    h1_style = ParagraphStyle(
        'SectionHeader',
        parent=styles['Heading1'],
        fontName='Helvetica-Bold',
        fontSize=14,
        leading=18,
        textColor=secondary_color,
        spaceBefore=12,
        spaceAfter=8,
        keepWithNext=True
    )
    
    body_style = ParagraphStyle(
        'BodyTextCustom',
        parent=styles['BodyText'],
        fontName='Helvetica',
        fontSize=10.5,
        leading=15,
        textColor=text_color,
        spaceAfter=8
    )
    
    bullet_style = ParagraphStyle(
        'BulletCustom',
        parent=body_style,
        leftIndent=15,
        firstLineIndent=-10,
        spaceAfter=4
    )
    
    table_text_style = ParagraphStyle(
        'TableText',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=9.5,
        leading=13,
        textColor=text_color
    )
    
    table_header_style = ParagraphStyle(
        'TableHeaderText',
        parent=table_text_style,
        fontName='Helvetica-Bold',
        textColor=colors.white
    )
    
    story = []
    
    # 1. Document Header / Title
    story.append(Paragraph("Digital CEO Boardroom Analysis", title_style))
    story.append(Paragraph(f"Session ID: {session_id}  |  Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M')}", subtitle_style))
    story.append(Spacer(1, 10))
    
    # 2. Executive Query
    query_title = Paragraph("<b>Business Inquiry Analyzed:</b>", h1_style)
    query_text = Paragraph(f'"{question}"', ParagraphStyle('QueryTxt', parent=body_style, fontName='Helvetica-Oblique', fontSize=11, leading=16, textColor=secondary_color, leftIndent=10))
    story.append(KeepTogether([query_title, query_text, Spacer(1, 10)]))
    
    # 3. Confidence Score & Summary
    story.append(Paragraph("Executive Summary", h1_style))
    score_p = Paragraph(f"<b>Boardroom Confidence Score: {int(confidence)}%</b>", ParagraphStyle('ScoreTxt', parent=body_style, textColor=accent_color, fontSize=12))
    story.append(score_p)
    story.append(Paragraph(summary, body_style))
    story.append(Spacer(1, 12))
    
    # 4. Pros & Cons Table
    story.append(Paragraph("Strategic Pros & Cons Assessment", h1_style))
    max_len = max(len(pros), len(cons))
    pros_cons_data = [[Paragraph("Strategic Advantages (Pros)", table_header_style), Paragraph("Identified Drawbacks (Cons)", table_header_style)]]
    
    for i in range(max_len):
        pro_val = f"• {pros[i]}" if i < len(pros) else ""
        con_val = f"• {cons[i]}" if i < len(cons) else ""
        pros_cons_data.append([
            Paragraph(pro_val, table_text_style),
            Paragraph(con_val, table_text_style)
        ])
        
    pc_table = Table(pros_cons_data, colWidths=[250, 250])
    pc_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (1, 0), secondary_color),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('TOPPADDING', (0, 0), (-1, -1), 6),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, bg_light]),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E0")),
    ]))
    story.append(pc_table)
    story.append(Spacer(1, 15))
    
    # 5. Risk Assessment Table
    story.append(Paragraph("Risk & Mitigation Matrix", h1_style))
    risk_data = [[Paragraph("Risk Scenario / Assumption", table_header_style), Paragraph("Mitigation Strategy", table_header_style)]]
    
    for r in risks:
        parts = r.split("Mitigation:") if "Mitigation:" in r else r.split("mitigation:")
        risk_name = parts[0].strip().replace("• ", "").replace("- ", "")
        mit_name = parts[1].strip() if len(parts) > 1 else "Investigate further operational/contractual protections."
        risk_data.append([
            Paragraph(f"⚠️ {risk_name}", table_text_style),
            Paragraph(mit_name, table_text_style)
        ])
        
    risk_table = Table(risk_data, colWidths=[250, 250])
    risk_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (1, 0), colors.HexColor("#742A2A")), # Dark Red-Brown
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('TOPPADDING', (0, 0), (-1, -1), 6),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, bg_light]),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E0")),
    ]))
    story.append(risk_table)
    story.append(Spacer(1, 15))
    
    # Page Break for Recommendation and Action Plan
    story.append(PageBreak())
    
    # 6. Recommendation
    story.append(Paragraph("CEO Boardroom Recommendation", h1_style))
    story.append(Paragraph(recommendation, body_style))
    story.append(Spacer(1, 12))
    
    # 7. 30-Day Action Plan
    story.append(Paragraph("Immediate 30-Day Action Plan", h1_style))
    for step in plan:
        cleaned_step = step.replace("• ", "").replace("- ", "").strip()
        story.append(Paragraph(f"<b>[ ]</b> {cleaned_step}", bullet_style))
    story.append(Spacer(1, 15))
    
    # 8. Detailed Specialist Briefs
    story.append(Paragraph("Specialist Reasoning Briefs", h1_style))
    for spec_name, thoughts in specialist_details.items():
        spec_hdr = Paragraph(f"<b>{spec_name.upper()} Agent Report</b>", ParagraphStyle('SpecHdr', parent=body_style, fontName='Helvetica-Bold', textColor=secondary_color))
        spec_body = Paragraph(thoughts.replace("\n", "<br/>"), ParagraphStyle('SpecBody', parent=body_style, fontSize=9.5, leading=14, leftIndent=10))
        story.append(KeepTogether([spec_hdr, spec_body, Spacer(1, 8)]))
        
    doc.build(story)
    return pdf_path
