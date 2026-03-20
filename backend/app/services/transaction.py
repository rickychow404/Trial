from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.repositories import portfolio as portfolio_repo
from app.repositories import transaction as txn_repo
from app.schemas.transaction import HoldingRead, TransactionCreate, TransactionRead


def list_transactions(
    db: Session, portfolio_id: int, ticker: str | None = None
) -> list[TransactionRead]:
    portfolio = portfolio_repo.get_by_id(db, portfolio_id)
    if not portfolio:
        raise HTTPException(status_code=404, detail="Portfolio not found")
    txns = txn_repo.get_by_portfolio(db, portfolio_id, ticker=ticker)
    return [TransactionRead.model_validate(t) for t in txns]


def add_transaction(db: Session, portfolio_id: int, data: TransactionCreate) -> TransactionRead:
    portfolio = portfolio_repo.get_by_id(db, portfolio_id)
    if not portfolio:
        raise HTTPException(status_code=404, detail="Portfolio not found")

    if data.transaction_type == "SELL":
        holdings = compute_holdings(db, portfolio_id)
        held = {h.ticker: h.total_shares for h in holdings}
        if data.ticker not in held or held[data.ticker] < data.shares:
            raise HTTPException(
                status_code=422,
                detail=f"Cannot sell {data.shares} shares of {data.ticker}: "
                f"only {held.get(data.ticker, 0)} held",
            )

    txn = txn_repo.create(
        db,
        portfolio_id=portfolio_id,
        ticker=data.ticker,
        transaction_type=data.transaction_type,
        shares=data.shares,
        price_per_share=data.price_per_share,
        transaction_date=data.transaction_date,
        notes=data.notes,
    )
    return TransactionRead.model_validate(txn)


def delete_transaction(db: Session, txn_id: int) -> None:
    txn = txn_repo.get_by_id(db, txn_id)
    if not txn:
        raise HTTPException(status_code=404, detail="Transaction not found")
    txn_repo.delete(db, txn)


def compute_holdings(db: Session, portfolio_id: int) -> list[HoldingRead]:
    txns = txn_repo.get_by_portfolio(db, portfolio_id)

    # Group by ticker and compute average cost basis
    state: dict[str, dict] = {}
    for t in txns:
        if t.ticker not in state:
            state[t.ticker] = {"shares": 0.0, "total_cost": 0.0, "realized_gain": 0.0}
        s = state[t.ticker]
        if t.transaction_type == "BUY":
            s["total_cost"] += t.shares * t.price_per_share
            s["shares"] += t.shares
        elif t.transaction_type == "SELL":
            if s["shares"] > 0:
                avg_cost = s["total_cost"] / s["shares"]
                s["realized_gain"] += (t.price_per_share - avg_cost) * t.shares
                s["total_cost"] -= avg_cost * t.shares
                s["shares"] -= t.shares

    holdings = []
    for ticker, s in state.items():
        if s["shares"] > 1e-9:
            holdings.append(
                HoldingRead(
                    ticker=ticker,
                    total_shares=round(s["shares"], 6),
                    avg_cost_basis=round(s["total_cost"] / s["shares"], 4),
                    total_invested=round(s["total_cost"], 2),
                    realized_gain=round(s["realized_gain"], 2),
                )
            )
    return holdings
