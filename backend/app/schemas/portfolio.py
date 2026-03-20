from datetime import datetime

from pydantic import BaseModel, ConfigDict


class PortfolioCreate(BaseModel):
    name: str
    description: str | None = None


class PortfolioUpdate(BaseModel):
    name: str | None = None
    description: str | None = None


class PortfolioRead(BaseModel):
    id: int
    name: str
    description: str | None
    created_at: datetime
    updated_at: datetime | None

    model_config = ConfigDict(from_attributes=True)


class HoldingSummary(BaseModel):
    ticker: str
    total_shares: float
    avg_cost_basis: float
    total_invested: float
    current_price: float | None = None
    market_value: float | None = None
    unrealized_gain: float | None = None
    unrealized_gain_pct: float | None = None


class PortfolioSummary(BaseModel):
    id: int
    name: str
    description: str | None
    created_at: datetime
    updated_at: datetime | None
    total_value: float | None = None
    total_cost: float | None = None
    total_gain: float | None = None
    total_gain_pct: float | None = None
    holdings_count: int = 0

    model_config = ConfigDict(from_attributes=True)


class PortfolioDetail(PortfolioSummary):
    holdings: list[HoldingSummary] = []
