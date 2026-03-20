from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.analytics import AnalyticsResponse, PerformanceResponse
from app.services import analytics

router = APIRouter(tags=["analytics"])


@router.get("/api/portfolios/{portfolio_id}/analytics", response_model=AnalyticsResponse)
def get_analytics(portfolio_id: int, db: Session = Depends(get_db)):
    return analytics.get_analytics(db, portfolio_id)


@router.get("/api/portfolios/{portfolio_id}/performance", response_model=PerformanceResponse)
def get_performance(
    portfolio_id: int,
    period: str = Query("1y"),
    db: Session = Depends(get_db),
):
    return analytics.get_performance(db, portfolio_id, period=period)
