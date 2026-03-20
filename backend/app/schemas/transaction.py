from datetime import date, datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, field_validator


class TransactionCreate(BaseModel):
    ticker: str
    transaction_type: Literal["BUY", "SELL"]
    shares: float
    price_per_share: float
    transaction_date: date
    notes: str | None = None

    @field_validator("ticker")
    @classmethod
    def uppercase_ticker(cls, v: str) -> str:
        return v.strip().upper()

    @field_validator("shares")
    @classmethod
    def validate_shares(cls, v: float) -> float:
        if v <= 0:
            raise ValueError("shares must be greater than 0")
        return v

    @field_validator("price_per_share")
    @classmethod
    def validate_price(cls, v: float) -> float:
        if v <= 0:
            raise ValueError("price_per_share must be greater than 0")
        return v


class TransactionRead(BaseModel):
    id: int
    portfolio_id: int
    ticker: str
    transaction_type: str
    shares: float
    price_per_share: float
    transaction_date: date
    notes: str | None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class HoldingRead(BaseModel):
    ticker: str
    total_shares: float
    avg_cost_basis: float
    total_invested: float
    realized_gain: float
