from math import sqrt

import numpy as np
import pandas as pd
from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.schemas.analytics import (
    AllocationItem,
    AnalyticsResponse,
    PerformancePoint,
    PerformanceResponse,
    RiskMetrics,
)
from app.services import market_data, transaction as txn_service

RISK_FREE_RATE = 0.05
BENCHMARK_TICKER = "^GSPC"


def get_analytics(db: Session, portfolio_id: int) -> AnalyticsResponse:
    holdings = txn_service.compute_holdings(db, portfolio_id)
    if not holdings:
        raise HTTPException(status_code=404, detail="No holdings in portfolio")

    tickers = [h.ticker for h in holdings]
    quotes = {q.ticker: q for q in market_data.get_batch_quotes(tickers)}

    total_value = 0.0
    total_cost = 0.0
    total_realized = 0.0
    allocation = []

    for h in holdings:
        q = quotes.get(h.ticker)
        price = q.current_price if q and q.current_price else 0
        mv = h.total_shares * price
        total_value += mv
        total_cost += h.total_invested
        total_realized += h.realized_gain
        allocation.append(
            AllocationItem(
                ticker=h.ticker,
                name=q.name if q else None,
                value=round(mv, 2),
                percentage=0,
            )
        )

    for a in allocation:
        a.percentage = round((a.value / total_value * 100) if total_value > 0 else 0, 2)

    unrealized = total_value - total_cost
    total_return = unrealized + total_realized
    total_return_pct = (total_return / total_cost * 100) if total_cost > 0 else 0

    risk = _compute_risk_metrics(holdings, allocation, total_value)

    return AnalyticsResponse(
        total_value=round(total_value, 2),
        total_cost=round(total_cost, 2),
        total_return=round(total_return, 2),
        total_return_pct=round(total_return_pct, 2),
        unrealized_gain=round(unrealized, 2),
        realized_gain=round(total_realized, 2),
        allocation=allocation,
        risk_metrics=risk,
    )


def _compute_risk_metrics(holdings, allocation, total_value) -> RiskMetrics:
    if not holdings or total_value <= 0:
        return RiskMetrics()

    try:
        tickers = [h.ticker for h in holdings]
        weights = np.array([a.value / total_value for a in allocation])

        # Get historical returns for all tickers
        returns_data = {}
        for ticker in tickers:
            hist = market_data.get_history(ticker, period="1y", interval="1d")
            closes = [p.close for p in hist.data if p.close is not None]
            if len(closes) > 1:
                series = pd.Series(closes)
                returns_data[ticker] = series.pct_change().dropna()

        if not returns_data:
            return RiskMetrics()

        returns_df = pd.DataFrame(returns_data).dropna()
        if returns_df.empty or len(returns_df) < 10:
            return RiskMetrics()

        # Portfolio returns (weighted)
        portfolio_returns = returns_df.values @ weights[: len(returns_df.columns)]

        # Annualized volatility
        vol = float(np.std(portfolio_returns, ddof=1) * sqrt(252))

        # Annualized return
        ann_return = float(np.mean(portfolio_returns) * 252)

        # Sharpe ratio
        sharpe = (ann_return - RISK_FREE_RATE) / vol if vol > 0 else None

        # Max drawdown
        cumulative = np.cumprod(1 + portfolio_returns)
        running_max = np.maximum.accumulate(cumulative)
        drawdowns = (cumulative - running_max) / running_max
        max_dd = float(np.min(drawdowns))

        # Beta vs benchmark
        beta = _compute_beta(portfolio_returns, returns_df)

        return RiskMetrics(
            sharpe_ratio=round(sharpe, 4) if sharpe is not None else None,
            annualized_volatility=round(vol, 4),
            max_drawdown=round(max_dd, 4),
            beta=round(beta, 4) if beta is not None else None,
        )
    except Exception:
        return RiskMetrics()


def _compute_beta(portfolio_returns, returns_df) -> float | None:
    try:
        bench_hist = market_data.get_history(BENCHMARK_TICKER, period="1y", interval="1d")
        bench_closes = [p.close for p in bench_hist.data if p.close is not None]
        if len(bench_closes) < 10:
            return None
        bench_returns = pd.Series(bench_closes).pct_change().dropna().values
        # Align lengths
        min_len = min(len(portfolio_returns), len(bench_returns))
        pr = portfolio_returns[-min_len:]
        br = bench_returns[-min_len:]
        cov = np.cov(pr, br)
        if cov[1, 1] > 0:
            return float(cov[0, 1] / cov[1, 1])
    except Exception:
        pass
    return None


def get_performance(
    db: Session, portfolio_id: int, period: str = "1y"
) -> PerformanceResponse:
    holdings = txn_service.compute_holdings(db, portfolio_id)
    if not holdings:
        raise HTTPException(status_code=404, detail="No holdings in portfolio")

    # Get historical prices for each holding
    ticker_histories: dict[str, list[tuple[str, float]]] = {}
    for h in holdings:
        try:
            hist = market_data.get_history(h.ticker, period=period, interval="1d")
            ticker_histories[h.ticker] = [
                (p.date, p.close) for p in hist.data if p.close is not None
            ]
        except Exception:
            pass

    # Get benchmark history
    try:
        bench = market_data.get_history(BENCHMARK_TICKER, period=period, interval="1d")
        bench_data = {p.date: p.close for p in bench.data if p.close is not None}
    except Exception:
        bench_data = {}

    if not ticker_histories:
        raise HTTPException(status_code=404, detail="No historical data available")

    # Build portfolio value series
    # Use all dates from the first ticker as reference
    first_ticker = list(ticker_histories.keys())[0]
    dates = [d for d, _ in ticker_histories[first_ticker]]

    # Build lookup dicts
    ticker_lookups = {}
    for ticker, data in ticker_histories.items():
        ticker_lookups[ticker] = {d: c for d, c in data}

    series = []
    for date_str in dates:
        port_val = 0
        for h in holdings:
            lookup = ticker_lookups.get(h.ticker, {})
            price = lookup.get(date_str)
            if price:
                port_val += h.total_shares * price

        bench_val = bench_data.get(date_str, 0)
        series.append(
            PerformancePoint(
                date=date_str,
                portfolio_value=round(port_val, 2),
                benchmark_value=round(bench_val, 2),
            )
        )

    # Normalize to 100
    if series and series[0].portfolio_value > 0:
        base_p = series[0].portfolio_value
        base_b = series[0].benchmark_value if series[0].benchmark_value > 0 else 1
        for s in series:
            s.portfolio_value = round(s.portfolio_value / base_p * 100, 2)
            s.benchmark_value = round(s.benchmark_value / base_b * 100, 2) if base_b else 0

    port_ret = series[-1].portfolio_value - 100 if series else 0
    bench_ret = series[-1].benchmark_value - 100 if series else 0

    return PerformanceResponse(
        series=series,
        portfolio_return_pct=round(port_ret, 2),
        benchmark_return_pct=round(bench_ret, 2),
    )
