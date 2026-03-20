from pydantic import BaseModel


class AllocationItem(BaseModel):
    ticker: str
    name: str | None = None
    value: float
    percentage: float


class RiskMetrics(BaseModel):
    sharpe_ratio: float | None = None
    annualized_volatility: float | None = None
    max_drawdown: float | None = None
    beta: float | None = None


class AnalyticsResponse(BaseModel):
    total_value: float
    total_cost: float
    total_return: float
    total_return_pct: float
    unrealized_gain: float
    realized_gain: float
    allocation: list[AllocationItem]
    risk_metrics: RiskMetrics


class PerformancePoint(BaseModel):
    date: str
    portfolio_value: float
    benchmark_value: float


class PerformanceResponse(BaseModel):
    series: list[PerformancePoint]
    portfolio_return_pct: float
    benchmark_return_pct: float
