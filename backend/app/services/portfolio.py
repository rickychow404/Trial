from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.repositories import portfolio as portfolio_repo
from app.schemas.portfolio import PortfolioCreate, PortfolioDetail, PortfolioSummary, PortfolioUpdate


def list_portfolios(db: Session) -> list[PortfolioSummary]:
    portfolios = portfolio_repo.get_all(db)
    results = []
    for p in portfolios:
        summary = PortfolioSummary.model_validate(p)
        summary.holdings_count = len({t.ticker for t in p.transactions if _net_shares(p.transactions, t.ticker) > 0})
        results.append(summary)
    return results


def get_portfolio(db: Session, portfolio_id: int) -> PortfolioDetail:
    portfolio = portfolio_repo.get_by_id(db, portfolio_id)
    if not portfolio:
        raise HTTPException(status_code=404, detail="Portfolio not found")
    detail = PortfolioDetail.model_validate(portfolio)
    detail.holdings_count = len({t.ticker for t in portfolio.transactions if _net_shares(portfolio.transactions, t.ticker) > 0})
    return detail


def create_portfolio(db: Session, data: PortfolioCreate) -> PortfolioSummary:
    portfolio = portfolio_repo.create(db, name=data.name, description=data.description)
    return PortfolioSummary.model_validate(portfolio)


def update_portfolio(db: Session, portfolio_id: int, data: PortfolioUpdate) -> PortfolioSummary:
    portfolio = portfolio_repo.get_by_id(db, portfolio_id)
    if not portfolio:
        raise HTTPException(status_code=404, detail="Portfolio not found")
    updated = portfolio_repo.update(db, portfolio, name=data.name, description=data.description)
    return PortfolioSummary.model_validate(updated)


def delete_portfolio(db: Session, portfolio_id: int) -> None:
    portfolio = portfolio_repo.get_by_id(db, portfolio_id)
    if not portfolio:
        raise HTTPException(status_code=404, detail="Portfolio not found")
    portfolio_repo.delete(db, portfolio)


def _net_shares(transactions, ticker: str) -> float:
    total = 0.0
    for t in transactions:
        if t.ticker == ticker:
            if t.transaction_type == "BUY":
                total += t.shares
            else:
                total -= t.shares
    return total
