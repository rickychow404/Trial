from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.services import rebalancing

router = APIRouter(tags=["rebalancing"])


@router.get("/api/portfolios/{portfolio_id}/rebalance/target")
def target_rebalance(
    portfolio_id: int,
    targets: str = Query(..., description="Comma-separated TICKER:PCT pairs, e.g. AAPL:60,GOOG:40"),
    db: Session = Depends(get_db),
):
    return rebalancing.target_rebalance(db, portfolio_id, targets)


@router.get("/api/portfolios/{portfolio_id}/rebalance/optimize")
def mpt_optimize(
    portfolio_id: int,
    risk_tolerance: str = Query("medium", description="low, medium, or high"),
    db: Session = Depends(get_db),
):
    return rebalancing.mpt_optimize(db, portfolio_id, risk_tolerance)
