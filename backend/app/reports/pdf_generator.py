from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from io import BytesIO


def build_company_pdf(company_data: dict) -> bytes:
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter, rightMargin=40, leftMargin=40, topMargin=40, bottomMargin=40)
    styles = getSampleStyleSheet()
    elements = []

    title_style = ParagraphStyle(
        name="Title",
        parent=styles["Title"],
        fontSize=22,
        leading=28,
        spaceAfter=18
    )
    header_style = ParagraphStyle(
        name="Header",
        parent=styles["Heading2"],
        fontSize=14,
        leading=18,
        spaceAfter=12,
        textColor=colors.HexColor("#1F3348")
    )
    body_style = ParagraphStyle(
        name="Body",
        parent=styles["BodyText"],
        fontSize=10,
        leading=14,
        spaceAfter=10
    )

    elements.append(Paragraph(company_data.get("name", "Company Report"), title_style))
    elements.append(Paragraph(company_data.get("overview", "Overview unavailable."), body_style))
    elements.append(Spacer(1, 12))

    elements.append(Paragraph("Key KPI Scores", header_style))
    kpis = company_data.get("kpis", {})
    kpi_table = [
        ["Overall", "Growth", "Risk", "Innovation"],
        [
            f"{kpis.get('overallScore', 0):.1f}",
            f"{kpis.get('growthScore', 0):.1f}",
            f"{kpis.get('riskScore', 0):.1f}",
            f"{kpis.get('innovationScore', 0):.1f}"
        ]
    ]
    table = Table(kpi_table, hAlign="LEFT", colWidths=[105, 105, 105, 105])
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0F172A")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTNAME", (0, 1), (-1, -1), "Helvetica"),
        ("FONTSIZE", (0, 0), (-1, -1), 10),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 8)
    ]))
    elements.append(table)
    elements.append(Spacer(1, 18))

    elements.append(Paragraph("Financial Metrics", header_style))
    financials = company_data.get("financials", [])[:5]
    fin_table = [["Year", "Revenue", "Net Income", "Margin"]]
    for row in financials:
        fin_table.append([
            row.get("year", ""),
            f"${row.get('revenue', 0):,.1f}B",
            f"${row.get('netIncome', 0):,.1f}B",
            f"{row.get('margin', 0):.1f}%"
        ])
    table = Table(fin_table, hAlign="LEFT", colWidths=[90, 130, 130, 90])
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0F172A")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTNAME", (0, 1), (-1, -1), "Helvetica"),
        ("FONTSIZE", (0, 0), (-1, -1), 9),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6)
    ]))
    elements.append(table)
    elements.append(Spacer(1, 18))

    elements.append(Paragraph("Market Share Snapshot", header_style))
    market_share = company_data.get("marketShare", [])[:4]
    share_lines = [f"• {item.get('name', 'Unknown')}: {item.get('share', 0):.1f}%" for item in market_share]
    elements.extend([Paragraph(line, body_style) for line in share_lines])
    elements.append(Spacer(1, 18))

    elements.append(Paragraph("Competitor Analysis", header_style))
    competitors = company_data.get("competitors", [])[:3]
    for competitor in competitors:
        elements.append(Paragraph(f"{competitor.get('name', '')} ({competitor.get('ticker', '')})", ParagraphStyle(name="CompTitle", parent=styles["Heading4"], fontSize=12, leading=14, spaceAfter=4)))
        elements.append(Paragraph(f"Market Cap: {competitor.get('marketCap', 'N/A')}, Revenue: {competitor.get('revenue', 'N/A')}", body_style))
        elements.append(Paragraph(f"Strengths: {', '.join(competitor.get('strengths', []))}", body_style))
        elements.append(Paragraph(f"Weaknesses: {', '.join(competitor.get('weaknesses', []))}", body_style))
        elements.append(Spacer(1, 8))

    elements.append(Spacer(1, 12))
    elements.append(Paragraph("Leadership Team", header_style))
    leadership = company_data.get("leadership", [])[:4]
    for leader in leadership:
        elements.append(Paragraph(f"{leader.get('name', '')} — {leader.get('role', '')}", ParagraphStyle(name="LeaderTitle", parent=styles["Heading5"], fontSize=11, leading=13, spaceAfter=2)))
        elements.append(Paragraph(leader.get('bio', ''), body_style))
    elements.append(Spacer(1, 12))

    elements.append(Paragraph("Products", header_style))
    products = company_data.get("products", [])[:5]
    for product in products:
        elements.append(Paragraph(f"{product.get('name', '')} — {product.get('segment', '')}", ParagraphStyle(name="ProductTitle", parent=styles["Heading5"], fontSize=11, leading=13, spaceAfter=2)))
        elements.append(Paragraph(product.get('description', ''), body_style))
        elements.append(Spacer(1, 6))

    doc.build(elements)
    buffer.seek(0)
    return buffer.read()
