from pydantic import BaseModel


class QuoteResponse(BaseModel):
    ticker: str
    name: str | None = None
    current_price: float | None = None
    previous_close: float | None = None
    day_change: float | None = None
    day_change_pct: float | None = None
    market_cap: float | None = None
    volume: int | None = None


class HistoryPoint(BaseModel):
    date: str
    open: float | None = None
    high: float | None = None
    low: float | None = None
    close: float | None = None
    volume: int | None = None


class HistoryResponse(BaseModel):
    ticker: str
    period: str
    data: list[HistoryPoint]
