from unittest.mock import MagicMock, patch

import numpy as np
import pandas as pd

from app.utils.cache import price_cache


def _setup(client):
    pid = client.post("/api/portfolios", json={"name": "Test"}).json()["id"]
    client.post(
        f"/api/portfolios/{pid}/transactions",
        json={"ticker": "AAPL", "transaction_type": "BUY", "shares": 10, "price_per_share": 150, "transaction_date": "2024-01-15"},
    )
    client.post(
        f"/api/portfolios/{pid}/transactions",
        json={"ticker": "GOOG", "transaction_type": "BUY", "shares": 10, "price_per_share": 140, "transaction_date": "2024-01-15"},
    )
    return pid


def _mock_quote(ticker):
    mock = MagicMock()
    prices = {"AAPL": 180.0, "GOOG": 160.0}
    mock.info = {
        "currentPrice": prices.get(ticker, 100),
        "previousClose": prices.get(ticker, 100) - 2,
        "shortName": ticker,
        "volume": 1000000,
    }
    dates = pd.date_range("2024-01-01", periods=100, freq="D")
    closes = 100 + np.cumsum(np.random.randn(100) * 0.5)
    mock.history.return_value = pd.DataFrame(
        {"Open": closes, "High": closes + 1, "Low": closes - 1, "Close": closes, "Volume": [1000] * 100},
        index=dates,
    )
    return mock


@patch("app.services.market_data.yf.Ticker")
def test_target_rebalance(mock_ticker_cls, client):
    price_cache.clear()
    mock_ticker_cls.side_effect = lambda t: _mock_quote(t)
    pid = _setup(client)

    resp = client.get(f"/api/portfolios/{pid}/rebalance/target?targets=AAPL:60,GOOG:40")
    assert resp.status_code == 200
    data = resp.json()
    assert len(data) == 2
    for rec in data:
        assert "ticker" in rec
        assert "action" in rec
        assert rec["action"] in ("BUY", "SELL")
    price_cache.clear()


@patch("app.services.market_data.yf.Ticker")
def test_target_rebalance_bad_sum(mock_ticker_cls, client):
    price_cache.clear()
    mock_ticker_cls.side_effect = lambda t: _mock_quote(t)
    pid = _setup(client)

    resp = client.get(f"/api/portfolios/{pid}/rebalance/target?targets=AAPL:30,GOOG:30")
    assert resp.status_code == 422
    price_cache.clear()


@patch("app.services.market_data.yf.Ticker")
def test_mpt_optimize(mock_ticker_cls, client):
    price_cache.clear()
    mock_ticker_cls.side_effect = lambda t: _mock_quote(t)
    pid = _setup(client)

    resp = client.get(f"/api/portfolios/{pid}/rebalance/optimize?risk_tolerance=medium")
    assert resp.status_code == 200
    data = resp.json()
    assert len(data) == 2
    total_pct = sum(r["target_pct"] for r in data)
    assert abs(total_pct - 100) < 0.1  # weights sum to 100%
    price_cache.clear()
