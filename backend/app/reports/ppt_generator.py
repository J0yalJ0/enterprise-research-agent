from pptx import Presentation
from pptx.util import Pt
from io import BytesIO


def _add_title_slide(prs: Presentation, title: str, subtitle: str) -> None:
    slide_layout = prs.slide_layouts[0]
    slide = prs.slides.add_slide(slide_layout)
    if slide.shapes.title:
        slide.shapes.title.text = title
    if len(slide.placeholders) > 1:
        slide.placeholders[1].text = subtitle


def _add_bullet_slide(prs: Presentation, title: str, bullets: list[str]) -> None:
    slide_layout = prs.slide_layouts[1]
    slide = prs.slides.add_slide(slide_layout)
    if slide.shapes.title:
        slide.shapes.title.text = title

    text_frame = None
    for shape in slide.shapes:
        if shape.has_text_frame and shape != slide.shapes.title:
            text_frame = shape.text_frame
            break

    if text_frame is None:
        return

    text_frame.clear()
    for bullet in bullets:
        p = text_frame.add_paragraph()
        p.text = bullet
        p.level = 0
        p.font.size = Pt(16)


def build_company_ppt(company_data: dict) -> bytes:
    prs = Presentation()
    title = company_data.get("name", "Company Report")
    subtitle = company_data.get("overview", "Executive summary provided by the research platform.")

    _add_title_slide(prs, title, "Strategic Intelligence Briefing")

    _add_bullet_slide(prs, "Executive Summary", [
        company_data.get("overview", "Overview not available."),
        f"Industry: {company_data.get('industry', 'N/A')}",
        f"Headquarters: {company_data.get('headquarters', 'N/A')}",
        f"Employees: {company_data.get('employees', 'N/A')}"
    ])

    kpis = company_data.get("kpis", {})
    _add_bullet_slide(prs, "KPI Snapshot", [
        f"Overall Score: {kpis.get('overallScore', 0):.1f}",
        f"Growth Score: {kpis.get('growthScore', 0):.1f}",
        f"Risk Score: {kpis.get('riskScore', 0):.1f}",
        f"Innovation Score: {kpis.get('innovationScore', 0):.1f}"
    ])

    financials = company_data.get("financials", [])[:4]
    fin_lines = [
        f"{row.get('year', '')}: Revenue ${row.get('revenue', 0):,.1f}B, Net Income ${row.get('netIncome', 0):,.1f}B, Margin {row.get('margin', 0):.1f}%"
        for row in financials
    ]
    _add_bullet_slide(prs, "Financial Overview", fin_lines or ["No financial metrics available."])

    market_share = company_data.get("marketShare", [])[:4]
    share_lines = [f"{item.get('name', 'Unknown')}: {item.get('share', 0):.1f}%" for item in market_share]
    _add_bullet_slide(prs, "Market Share", share_lines or ["No market share data available."])

    competitors = company_data.get("competitors", [])[:4]
    competitor_lines = [
        f"{comp.get('name', '')} ({comp.get('ticker', '')}) — {comp.get('marketCap', '')}"
        for comp in competitors
    ]
    _add_bullet_slide(prs, "Top Competitors", competitor_lines or ["No competitor details available."])

    _add_bullet_slide(prs, "Conclusion", [
        "The company demonstrates a strong strategic position supported by core product strengths.",
        "Monitor macro risk, execution cadence, and competitive intensity.",
        "Use this slide deck to support executive briefing and investment decision making."
    ])

    buffer = BytesIO()
    prs.save(buffer)
    buffer.seek(0)
    return buffer.read()
