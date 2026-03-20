from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.transaction import HoldingRead, TransactionCreate, TransactionRead
from app.services import transaction as txn_service

router = APIRouter(tags=["transactions"])


@router.get("/api/portfolios/{portfolio_id}/transactions", response_model=list[TransactionRead])
def list_transactions(
    portfolio_id: int,
    ticker: str | None = Query(None),
    db: Session = Depends(get_db),
):
    return txn_service.list_transactions(db, portfolio_id, ticker=ticker)


@router.post(
    "/api/portfolios/{portfolio_id}/transactions",
    response_model=TransactionRead,
    status_code=201,
)
def add_transaction(
    portfolio_id: int,
    data: TransactionCreate,
    db: Session = Depends(get_db),
):
    return txn_service.add_transaction(db, portfolio_id, data)


@router.delete("/api/transactions/{txn_id}", status_code=204)
def delete_transaction(txn_id: int, db: Session = Depends(get_db)):
    txn_service.delete_transaction(db, txn_id)


@router.get(
    "/api/portfolios/{portfolio_id}/holdings",
    response_model=list[HoldingRead],
)
def get_holdings(portfolio_id: int, db: Session = Depends(get_db)):
    return txn_service.compute_holdings(db, portfolio_id)
