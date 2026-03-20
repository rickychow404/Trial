import numpy as np
import pandas as pd
from fastapi import HTTPException
from scipy.optimize import minimize
from sqlalchemy.orm import Session

from app.schemas.transaction import HoldingRead
from app.services import market_data, transaction as txn_service

RISK_TOLERANCE_MAP = {"low": 5.0, "medium": 2.0, "high": 0.5}


def target_rebalance(db: Session, portfolio_id: int, targets_str: str) -> list[dict]:
    """Target-based rebalance. targets_str: 'AAPL:40,GOOG:60'"""
    holdings = txn_service.compute_holdings(db, portfolio_id)
    if not holdings:
        raise HTTPException(status_code=404, detail="No holdings")

    # Parse targets
    targets = {}
    for pair in targets_str.split(","):
        parts = pair.strip().split(":")
        if len(parts) == 2:
            targets[parts[0].strip().upper()] = float(parts[1].strip())

    if abs(sum(targets.values()) - 100) > 0.01:
        raise HTTPException(status_code=422, detail="Target percentages must sum to 100")

    quotes = {q.ticker: q for q in market_data.get_batch_quotes(list(targets.keys()))}
    total_value = sum(
        h.total_shares * (quotes[h.ticker].current_price or 0)
        for h in holdings
        if h.ticker in quotes and quotes[h.ticker].current_price
    )

    if total_value <= 0:
        raise HTTPException(status_code=422, detail="Cannot compute portfolio value")

    current_alloc = {}
    for h in holdings:
        q = quotes.get(h.ticker)
        if q and q.current_price:
            current_alloc[h.ticker] = {
                "value": h.total_shares * q.current_price,
                "shares": h.total_shares,
                "price": q.current_price,
            }

    recommendations = []
    for ticker, target_pct in targets.items():
        target_value = total_value * target_pct / 100
        current = current_alloc.get(ticker, {"value": 0, "shares": 0, "price": 0})
        price = current["price"] or (quotes[ticker].current_price if ticker in quotes else 0)
        if not price:
            continue
        delta_value = target_value - current["value"]
        delta_shares = delta_value / price
        current_pct = (current["value"] / total_value * 100) if total_value > 0 else 0

        recommendations.append({
            "ticker": ticker,
            "current_pct": round(current_pct, 2),
            "target_pct": target_pct,
            "action": "BUY" if delta_shares > 0 else "SELL",
            "shares": round(abs(delta_shares), 4),
            "estimated_value": round(abs(delta_value), 2),
        })

    return recommendations


def mpt_optimize(db: Session, portfolio_id: int, risk_tolerance: str = "medium") -> list[dict]:
    """Markowitz optimization."""
    holdings = txn_service.compute_holdings(db, portfolio_id)
    if not holdings or len(holdings) < 2:
        raise HTTPException(status_code=422, detail="Need at least 2 holdings for optimization")

    lambda_val = RISK_TOLERANCE_MAP.get(risk_tolerance, 2.0)

    # Fetch historical returns
    returns_data = {}
    for h in holdings:
        try:
            hist = market_data.get_history(h.ticker, period="1y", interval="1d")
            closes = [p.close for p in hist.data if p.close is not None]
            if len(closes) > 20:
                returns_data[h.ticker] = pd.Series(closes).pct_change().dropna().values
        except Exception:
            pass

    if len(returns_data) < 2:
        raise HTTPException(status_code=422, detail="Insufficient historical data")

    # Align return series lengths
    min_len = min(len(r) for r in returns_data.values())
    tickers = list(returns_data.keys())
    returns_matrix = np.column_stack([returns_data[t][-min_len:] for t in tickers])

    # Expected returns and covariance
    mu = np.mean(returns_matrix, axis=0) * 252  # annualized
    sigma = np.cov(returns_matrix.T) * 252

    n = len(tickers)

    def neg_utility(w):
        ret = w @ mu
        risk = w @ sigma @ w
        return -(ret - (lambda_val / 2) * risk)

    constraints = [{"type": "eq", "fun": lambda w: np.sum(w) - 1.0}]
    bounds = [(0.0, 1.0)] * n
    x0 = np.ones(n) / n

    result = minimize(neg_utility, x0, method="SLSQP", bounds=bounds, constraints=constraints)

    if not result.success:
        raise HTTPException(status_code=500, detail="Optimization failed")

    optimal_weights = result.x
    quotes = {q.ticker: q for q in market_data.get_batch_quotes(tickers)}

    total_value = sum(
        h.total_shares * (quotes[h.ticker].current_price or 0)
        for h in holdings
        if h.ticker in quotes and quotes[h.ticker].current_price
    )

    current_alloc = {}
    for h in holdings:
        q = quotes.get(h.ticker)
        if q and q.current_price:
            current_alloc[h.ticker] = {
                "value": h.total_shares * q.current_price,
                "shares": h.total_shares,
                "price": q.current_price,
            }

    recommendations = []
    for i, ticker in enumerate(tickers):
        target_pct = optimal_weights[i] * 100
        target_value = total_value * optimal_weights[i]
        current = current_alloc.get(ticker, {"value": 0, "price": 0})
        price = current["price"] or 1
        delta_value = target_value - current["value"]
        delta_shares = delta_value / price
        current_pct = (current["value"] / total_value * 100) if total_value > 0 else 0

        recommendations.append({
            "ticker": ticker,
            "current_pct": round(current_pct, 2),
            "target_pct": round(target_pct, 2),
            "action": "BUY" if delta_shares > 0 else "SELL",
            "shares": round(abs(delta_shares), 4),
            "estimated_value": round(abs(delta_value), 2),
        })

    return recommendations
