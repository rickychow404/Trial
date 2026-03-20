from unittest.mock import MagicMock, patch

import pandas as pd

from app.utils.cache import price_cache


def _setup_portfolio_with_holdings(client):
    pid = client.post("/api/portfolios", json={"name": "Test"}).json()["id"]
    client.post(
        f"/api/portfolios/{pid}/transactions",
        json={"ticker": "AAPL", "transaction_type": "BUY", "shares": 10, "price_per_share": 150, "transaction_date": "2024-01-15"},
    )
    client.post(
        f"/api/portfolios/{pid}/transactions",
        json={"ticker": "GOOG", "transaction_type": "BUY", "shares": 5, "price_per_share": 140, "transaction_date": "2024-01-15"},
    )
    return pid


def _mock_quote(ticker):
    mock = MagicMock()
    prices = {"AAPL": 180.0, "GOOG": 170.0, "^GSPC": 5000.0}
    mock.info = {
        "currentPrice": prices.get(ticker, 100),
        "previousClose": prices.get(ticker, 100) - 2,
        "shortName": ticker,
        "marketCap": 1000000000,
        "volume": 10000000,
    }
    dates = pd.date_range("2024-01-01", periods=100, freq="D")
    import numpy as np
    closes = 100 + np.cumsum(np.random.randn(100) * 0.5)
    mock.history.return_value = pd.DataFrame(
        {"Open": closes, "High": closes + 1, "Low": closes - 1, "Close": closes, "Volume": [1000] * 100},
        index=dates,
    )
    return mock


@patch("app.services.market_data.yf.Ticker")
def test_analytics_endpoint(mock_ticker_cls, client):
    price_cache.clear()
    mock_ticker_cls.side_effect = lambda t: _mock_quote(t)
    pid = _setup_portfolio_with_holdings(client)

    resp = client.get(f"/api/portfolios/{pid}/analytics")
    assert resp.status_code == 200
    data = resp.json()
    assert data["total_value"] > 0
    assert len(data["allocation"]) == 2
    assert data["risk_metrics"] is not None
    price_cache.clear()


@patch("app.services.market_data.yf.Ticker")
def test_performance_endpoint(mock_ticker_cls, client):
    price_cache.clear()
    mock_ticker_cls.side_effect = lambda t: _mock_quote(t)
    pid = _setup_portfolio_with_holdings(client)

    resp = client.get(f"/api/portfolios/{pid}/performance?period=3mo")
    assert resp.status_code == 200
    data = resp.json()
    assert len(data["series"]) > 0
    assert "portfolio_return_pct" in data
    price_cache.clear()


def test_analytics_no_holdings(client):
    pid = client.post("/api/portfolios", json={"name": "Empty"}).json()["id"]
    resp = client.get(f"/api/portfolios/{pid}/analytics")
    assert resp.status_code == 404
