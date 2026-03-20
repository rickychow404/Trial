import smtplib
from datetime import date, datetime
from email.mime.application import MIMEApplication
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from pathlib import Path

import yfinance as yf
from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.config import settings
from app.repositories import portfolio as portfolio_repo
from app.repositories import report as report_repo
from app.schemas.report import ReportRead
from app.services import market_data, transaction as txn_service
from app.utils.pdf import build_news_pdf

INDEX_TICKERS = ["^GSPC", "^DJI", "^IXIC", "^RUT"]
INDEX_NAMES = {
    "^GSPC": "S&P 500",
    "^DJI": "Dow Jones",
    "^IXIC": "NASDAQ",
    "^RUT": "Russell 2000",
}


def fetch_news_for_ticker(ticker: str) -> list[dict]:
    """Fetch news articles for a given ticker using yfinance."""
    try:
        t = yf.Ticker(ticker)
        raw_news = t.news
        if not raw_news:
            return []

        articles = []
        for item in raw_news[:10]:
            pub_time = ""
            if "providerPublishTime" in item:
                try:
                    pub_time = datetime.fromtimestamp(item["providerPublishTime"]).strftime(
                        "%Y-%m-%d %H:%M"
                    )
                except (ValueError, TypeError, OSError):
                    pass
            elif "publishedDate" in item:
                pub_time = str(item["publishedDate"])

            articles.append({
                "title": item.get("title", "Untitled"),
                "publisher": item.get("publisher", "Unknown"),
                "link": item.get("link", ""),
                "publish_time": pub_time,
                "summary": item.get("summary", ""),
            })
        return articles
    except Exception:
        return []


def fetch_market_overview() -> list[dict]:
    """Fetch current quotes for major indices."""
    overview = []
    for ticker in INDEX_TICKERS:
        try:
            q = market_data.get_quote(ticker)
            overview.append({
                "ticker": ticker,
                "name": INDEX_NAMES.get(ticker, q.name or ticker),
                "current_price": q.current_price,
                "day_change": q.day_change,
                "day_change_pct": q.day_change_pct,
            })
        except Exception:
            overview.append({
                "ticker": ticker,
                "name": INDEX_NAMES.get(ticker, ticker),
                "current_price": None,
                "day_change": None,
                "day_change_pct": None,
            })
    return overview


def generate_news_pdf(
    db: Session,
    portfolio_id: int | None = None,
    send_email: bool = False,
) -> ReportRead:
    """Generate a news PDF report for holdings."""
    # Gather tickers from portfolio(s)
    tickers = set()
    if portfolio_id:
        holdings = txn_service.compute_holdings(db, portfolio_id)
        tickers = {h.ticker for h in holdings}
    else:
        portfolios = portfolio_repo.get_all(db)
        for p in portfolios:
            holdings = txn_service.compute_holdings(db, p.id)
            tickers.update(h.ticker for h in holdings)

    if not tickers:
        raise HTTPException(status_code=404, detail="No holdings found to generate news for")

    # Fetch market overview
    market_overview = fetch_market_overview()

    # Fetch news per ticker
    news_by_ticker = {}
    seen_titles = set()
    for ticker in sorted(tickers):
        articles = fetch_news_for_ticker(ticker)
        # Deduplicate by title
        unique = []
        for a in articles:
            if a["title"] not in seen_titles:
                seen_titles.add(a["title"])
                unique.append(a)
        news_by_ticker[ticker] = unique

    # Build PDF
    today = date.today().isoformat()
    filename = f"news_report_{today}.pdf"
    reports_dir = Path(settings.REPORTS_DIR)
    reports_dir.mkdir(parents=True, exist_ok=True)
    filepath = reports_dir / filename

    # If file already exists, add timestamp
    if filepath.exists():
        ts = datetime.now().strftime("%H%M%S")
        filename = f"news_report_{today}_{ts}.pdf"
        filepath = reports_dir / filename

    build_news_pdf(
        filepath=filepath,
        report_date=today,
        market_overview=market_overview,
        news_by_ticker=news_by_ticker,
    )

    # Save report record
    emailed = False
    if send_email and settings.SMTP_ENABLED:
        try:
            _send_email(str(filepath), filename)
            emailed = True
        except Exception:
            pass

    report = report_repo.create(
        db,
        portfolio_id=portfolio_id,
        filename=filename,
        file_path=str(filepath),
        report_type="NEWS_PDF",
        emailed=emailed,
    )

    return ReportRead.model_validate(report)


def _send_email(filepath: str, filename: str) -> None:
    """Send the PDF report via SMTP."""
    msg = MIMEMultipart()
    msg["From"] = settings.SMTP_USER
    msg["To"] = settings.SMTP_RECIPIENT
    msg["Subject"] = f"Daily Portfolio News Report - {date.today().isoformat()}"

    body = "Please find attached your daily portfolio news report."
    msg.attach(MIMEText(body, "plain"))

    with open(filepath, "rb") as f:
        attachment = MIMEApplication(f.read(), _subtype="pdf")
        attachment.add_header("Content-Disposition", "attachment", filename=filename)
        msg.attach(attachment)

    with smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT) as server:
        server.starttls()
        server.login(settings.SMTP_USER, settings.SMTP_PASSWORD)
        server.send_message(msg)
