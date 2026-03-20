import tempfile
from pathlib import Path
from unittest.mock import MagicMock, patch

from app.utils.cache import price_cache


def _setup(client):
    pid = client.post("/api/portfolios", json={"name": "Test"}).json()["id"]
    client.post(
        f"/api/portfolios/{pid}/transactions",
        json={"ticker": "AAPL", "transaction_type": "BUY", "shares": 10, "price_per_share": 150, "transaction_date": "2024-01-15"},
    )
    return pid


def _mock_ticker(ticker):
    mock = MagicMock()
    mock.info = {
        "currentPrice": 180.0,
        "previousClose": 178.0,
        "shortName": f"{ticker} Inc.",
        "volume": 1000000,
    }
    mock.news = [
        {
            "title": f"Breaking: {ticker} announces new product",
            "publisher": "Reuters",
            "link": "https://example.com/news1",
            "providerPublishTime": 1700000000,
        },
        {
            "title": f"{ticker} Q4 earnings beat expectations",
            "publisher": "Bloomberg",
            "link": "https://example.com/news2",
            "providerPublishTime": 1700100000,
            "summary": "The company reported strong earnings...",
        },
    ]
    return mock


@patch("app.services.report.yf.Ticker")
@patch("app.services.market_data.yf.Ticker")
@patch("app.config.settings")
def test_generate_news_pdf(mock_settings, mock_market_ticker, mock_report_ticker, client):
    price_cache.clear()
    mock_market_ticker.side_effect = lambda t: _mock_ticker(t)
    mock_report_ticker.side_effect = lambda t: _mock_ticker(t)

    with tempfile.TemporaryDirectory() as tmpdir:
        mock_settings.REPORTS_DIR = tmpdir
        mock_settings.DATABASE_URL = "sqlite:///:memory:"
        mock_settings.CACHE_TTL_SECONDS = 300
        mock_settings.SMTP_ENABLED = False
        mock_settings.SMTP_HOST = ""
        mock_settings.SMTP_PORT = 587
        mock_settings.SMTP_USER = ""
        mock_settings.SMTP_PASSWORD = ""
        mock_settings.SMTP_RECIPIENT = ""

        pid = _setup(client)
        resp = client.post(f"/api/reports/news-pdf?portfolio_id={pid}")
        assert resp.status_code == 201
        data = resp.json()
        assert data["filename"].startswith("news_report_")
        assert data["report_type"] == "NEWS_PDF"

        # Verify PDF exists and has magic bytes
        pdf_path = Path(data["file_path"])
        assert pdf_path.exists()
        with open(pdf_path, "rb") as f:
            magic = f.read(5)
        assert magic == b"%PDF-"

    price_cache.clear()


@patch("app.services.report.yf.Ticker")
@patch("app.services.market_data.yf.Ticker")
@patch("app.config.settings")
def test_list_and_download_reports(mock_settings, mock_market_ticker, mock_report_ticker, client):
    price_cache.clear()
    mock_market_ticker.side_effect = lambda t: _mock_ticker(t)
    mock_report_ticker.side_effect = lambda t: _mock_ticker(t)

    with tempfile.TemporaryDirectory() as tmpdir:
        mock_settings.REPORTS_DIR = tmpdir
        mock_settings.DATABASE_URL = "sqlite:///:memory:"
        mock_settings.CACHE_TTL_SECONDS = 300
        mock_settings.SMTP_ENABLED = False
        mock_settings.SMTP_HOST = ""
        mock_settings.SMTP_PORT = 587
        mock_settings.SMTP_USER = ""
        mock_settings.SMTP_PASSWORD = ""
        mock_settings.SMTP_RECIPIENT = ""

        pid = _setup(client)
        create_resp = client.post(f"/api/reports/news-pdf?portfolio_id={pid}")
        report_id = create_resp.json()["id"]

        # List
        resp = client.get("/api/reports")
        assert resp.status_code == 200
        assert len(resp.json()) >= 1

        # Download
        resp = client.get(f"/api/reports/{report_id}/download")
        assert resp.status_code == 200
        assert resp.headers["content-type"] == "application/pdf"

    price_cache.clear()
