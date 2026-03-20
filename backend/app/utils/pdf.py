from datetime import datetime
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import (
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)


def get_styles():
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(
        "ReportTitle",
        parent=styles["Title"],
        fontSize=22,
        textColor=colors.HexColor("#2C3E50"),
        spaceAfter=20,
    ))
    styles.add(ParagraphStyle(
        "SectionHeading",
        parent=styles["Heading2"],
        fontSize=14,
        textColor=colors.HexColor("#34495E"),
        spaceBefore=16,
        spaceAfter=8,
    ))
    styles.add(ParagraphStyle(
        "TickerHeading",
        parent=styles["Heading3"],
        fontSize=12,
        textColor=colors.HexColor("#2980B9"),
        spaceBefore=12,
        spaceAfter=4,
    ))
    styles.add(ParagraphStyle(
        "NewsTitle",
        parent=styles["Normal"],
        fontSize=10,
        textColor=colors.HexColor("#2C3E50"),
        fontName="Helvetica-Bold",
        spaceAfter=2,
    ))
    styles.add(ParagraphStyle(
        "NewsMeta",
        parent=styles["Normal"],
        fontSize=8,
        textColor=colors.grey,
        spaceAfter=2,
    ))
    styles.add(ParagraphStyle(
        "NewsSummary",
        parent=styles["Normal"],
        fontSize=9,
        textColor=colors.HexColor("#555555"),
        spaceAfter=8,
    ))
    return styles


MARKET_TABLE_STYLE = TableStyle([
    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#2C3E50")),
    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
    ("FONTSIZE", (0, 0), (-1, 0), 10),
    ("BOTTOMPADDING", (0, 0), (-1, 0), 8),
    ("TOPPADDING", (0, 0), (-1, 0), 8),
    ("BACKGROUND", (0, 1), (-1, -1), colors.HexColor("#F8F9FA")),
    ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F8F9FA")]),
    ("FONTSIZE", (0, 1), (-1, -1), 9),
    ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#DEE2E6")),
    ("TOPPADDING", (0, 1), (-1, -1), 5),
    ("BOTTOMPADDING", (0, 1), (-1, -1), 5),
])


def _page_header_footer(canvas, doc):
    canvas.saveState()
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(colors.grey)
    canvas.drawString(
        inch, A4[1] - 0.5 * inch,
        f"Portfolio News Report — Generated {datetime.now().strftime('%Y-%m-%d %H:%M')}"
    )
    canvas.drawRightString(A4[0] - inch, 0.5 * inch, f"Page {doc.page}")
    canvas.restoreState()


def build_news_pdf(
    filepath: str | Path,
    report_date: str,
    market_overview: list[dict],
    news_by_ticker: dict[str, list[dict]],
) -> str:
    filepath = str(filepath)
    doc = SimpleDocTemplate(
        filepath,
        pagesize=A4,
        rightMargin=inch * 0.75,
        leftMargin=inch * 0.75,
        topMargin=inch,
        bottomMargin=inch * 0.75,
    )

    styles = get_styles()
    elements = []

    # Title
    elements.append(Paragraph("Daily Portfolio News Report", styles["ReportTitle"]))
    elements.append(Paragraph(f"Date: {report_date}", styles["Normal"]))
    elements.append(Spacer(1, 12))

    # Market Overview
    if market_overview:
        elements.append(Paragraph("Market Overview", styles["SectionHeading"]))
        table_data = [["Index", "Price", "Change", "Change %"]]
        for m in market_overview:
            change_str = f"{m.get('day_change', 0):+.2f}" if m.get("day_change") is not None else "N/A"
            pct_str = f"{m.get('day_change_pct', 0):+.2f}%" if m.get("day_change_pct") is not None else "N/A"
            table_data.append([
                m.get("name", m.get("ticker", "—")),
                f"${m.get('current_price', 0):,.2f}" if m.get("current_price") else "N/A",
                change_str,
                pct_str,
            ])
        table = Table(table_data, colWidths=[180, 100, 80, 80])
        table.setStyle(MARKET_TABLE_STYLE)
        elements.append(table)
        elements.append(Spacer(1, 16))

    # News per ticker
    if news_by_ticker:
        elements.append(Paragraph("Holdings News", styles["SectionHeading"]))
        for ticker, articles in news_by_ticker.items():
            elements.append(Paragraph(f"{ticker}", styles["TickerHeading"]))
            if not articles:
                elements.append(Paragraph("No recent news available.", styles["Normal"]))
                elements.append(Spacer(1, 8))
                continue
            for art in articles[:5]:  # Max 5 articles per ticker
                title = art.get("title", "Untitled")
                publisher = art.get("publisher", "Unknown")
                pub_time = art.get("publish_time", "")
                link = art.get("link", "")
                summary = art.get("summary", "")

                if link:
                    elements.append(Paragraph(
                        f'<a href="{link}" color="blue">{title}</a>',
                        styles["NewsTitle"],
                    ))
                else:
                    elements.append(Paragraph(title, styles["NewsTitle"]))

                elements.append(Paragraph(f"{publisher} | {pub_time}", styles["NewsMeta"]))

                if summary:
                    elements.append(Paragraph(summary, styles["NewsSummary"]))
                else:
                    elements.append(Spacer(1, 6))

    if not news_by_ticker:
        elements.append(Paragraph("No holdings found. Add transactions to see news.", styles["Normal"]))

    doc.build(elements, onFirstPage=_page_header_footer, onLaterPages=_page_header_footer)
    return filepath
