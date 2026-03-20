from unittest.mock import MagicMock, patch

import pandas as pd
import pytest

from app.utils.cache import price_cache


@pytest.fixture(autouse=True)
def clear_cache():
    price_cache.clear()
    yield
    price_cache.clear()


MOCK_INFO = {
    "shortName": "Apple Inc.",
    "currentPrice": 180.0,
    "previousClose": 178.0,
    "marketCap": 2800000000000,
    "volume": 50000000,
}


@patch("app.services.market_data.yf.Ticker")
def test_get_quote(mock_ticker_cls, client):
    mock_ticker = MagicMock()
    mock_ticker.info = MOCK_INFO
    mock_ticker_cls.return_value = mock_ticker

    resp = client.get("/api/market/quote/AAPL")
    assert resp.status_code == 200
    data = resp.json()
    assert data["ticker"] == "AAPL"
    assert data["current_price"] == 180.0
    assert data["name"] == "Apple Inc."
    assert abs(data["day_change"] - 2.0) < 0.01


@patch("app.services.market_data.yf.Ticker")
def test_get_quote_cached(mock_ticker_cls, client):
    mock_ticker = MagicMock()
    mock_ticker.info = MOCK_INFO
    mock_ticker_cls.return_value = mock_ticker

    client.get("/api/market/quote/AAPL")
    client.get("/api/market/quote/AAPL")
    # Should only call yfinance once due to cache
    assert mock_ticker_cls.call_count == 1


@patch("app.services.market_data.yf.Ticker")
def test_get_quote_not_found(mock_ticker_cls, client):
    mock_ticker = MagicMock()
    mock_ticker.info = {}
    mock_ticker_cls.return_value = mock_ticker

    resp = client.get("/api/market/quote/FAKEXYZ")
    assert resp.status_code == 404


@patch("app.services.market_data.yf.Ticker")
def test_batch_quotes(mock_ticker_cls, client):
    mock_ticker = MagicMock()
    mock_ticker.info = MOCK_INFO
    mock_ticker_cls.return_value = mock_ticker

    resp = client.get("/api/market/batch?tickers=AAPL,GOOG")
    assert resp.status_code == 200
    assert len(resp.json()) == 2


@patch("app.services.market_data.yf.Ticker")
def test_get_history(mock_ticker_cls, client):
    mock_ticker = MagicMock()
    dates = pd.date_range("2024-01-01", periods=5, freq="D")
    mock_ticker.history.return_value = pd.DataFrame(
        {
            "Open": [100, 101, 102, 103, 104],
            "High": [105, 106, 107, 108, 109],
            "Low": [95, 96, 97, 98, 99],
            "Close": [102, 103, 104, 105, 106],
            "Volume": [1000, 1100, 1200, 1300, 1400],
        },
        index=dates,
    )
    mock_ticker_cls.return_value = mock_ticker

    resp = client.get("/api/market/history/AAPL?period=5d&interval=1d")
    assert resp.status_code == 200
    data = resp.json()
    assert data["ticker"] == "AAPL"
    assert len(data["data"]) == 5
