from fastapi import APIRouter, Query

from app.schemas.market import HistoryResponse, QuoteResponse
from app.services import market_data

router = APIRouter(prefix="/api/market", tags=["market"])


@router.get("/quote/{ticker}", response_model=QuoteResponse)
def get_quote(ticker: str):
    return market_data.get_quote(ticker)


@router.get("/batch", response_model=list[QuoteResponse])
def get_batch_quotes(tickers: str = Query(..., description="Comma-separated tickers")):
    ticker_list = [t.strip() for t in tickers.split(",") if t.strip()]
    return market_data.get_batch_quotes(ticker_list)


@router.get("/history/{ticker}", response_model=HistoryResponse)
def get_history(
    ticker: str,
    period: str = Query("1y"),
    interval: str = Query("1d"),
):
    return market_data.get_history(ticker, period=period, interval=interval)
