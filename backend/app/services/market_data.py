import yfinance as yf
from fastapi import HTTPException

from app.schemas.market import HistoryPoint, HistoryResponse, QuoteResponse
from app.utils.cache import price_cache


def get_quote(ticker: str) -> QuoteResponse:
    ticker = ticker.upper()
    cached = price_cache.get(f"quote:{ticker}")
    if cached:
        return cached

    try:
        t = yf.Ticker(ticker)
        info = t.info
    except Exception:
        raise HTTPException(status_code=404, detail=f"Ticker {ticker} not found")

    if not info or info.get("regularMarketPrice") is None and info.get("currentPrice") is None:
        raise HTTPException(status_code=404, detail=f"No data for ticker {ticker}")

    current = info.get("currentPrice") or info.get("regularMarketPrice")
    prev_close = info.get("previousClose") or info.get("regularMarketPreviousClose")
    day_change = None
    day_change_pct = None
    if current and prev_close:
        day_change = round(current - prev_close, 4)
        day_change_pct = round((day_change / prev_close) * 100, 4)

    quote = QuoteResponse(
        ticker=ticker,
        name=info.get("shortName") or info.get("longName"),
        current_price=current,
        previous_close=prev_close,
        day_change=day_change,
        day_change_pct=day_change_pct,
        market_cap=info.get("marketCap"),
        volume=info.get("volume"),
    )
    price_cache.set(f"quote:{ticker}", quote)
    return quote


def get_batch_quotes(tickers: list[str]) -> list[QuoteResponse]:
    results = []
    for ticker in tickers:
        try:
            results.append(get_quote(ticker))
        except HTTPException:
            pass
    return results


def get_history(ticker: str, period: str = "1y", interval: str = "1d") -> HistoryResponse:
    ticker = ticker.upper()
    cache_key = f"history:{ticker}:{period}:{interval}"
    cached = price_cache.get(cache_key)
    if cached:
        return cached

    try:
        t = yf.Ticker(ticker)
        df = t.history(period=period, interval=interval)
    except Exception:
        raise HTTPException(status_code=404, detail=f"No history for ticker {ticker}")

    if df.empty:
        raise HTTPException(status_code=404, detail=f"No history data for {ticker}")

    data = []
    for date_idx, row in df.iterrows():
        data.append(
            HistoryPoint(
                date=str(date_idx.date()) if hasattr(date_idx, "date") else str(date_idx),
                open=round(row.get("Open", 0), 4) if row.get("Open") is not None else None,
                high=round(row.get("High", 0), 4) if row.get("High") is not None else None,
                low=round(row.get("Low", 0), 4) if row.get("Low") is not None else None,
                close=round(row.get("Close", 0), 4) if row.get("Close") is not None else None,
                volume=int(row.get("Volume", 0)) if row.get("Volume") is not None else None,
            )
        )

    result = HistoryResponse(ticker=ticker, period=period, data=data)
    price_cache.set(cache_key, result, ttl=600)
    return result
