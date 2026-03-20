from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.transaction import Transaction


def get_by_portfolio(db: Session, portfolio_id: int, ticker: str | None = None) -> list[Transaction]:
    stmt = (
        select(Transaction)
        .where(Transaction.portfolio_id == portfolio_id)
        .order_by(Transaction.transaction_date, Transaction.id)
    )
    if ticker:
        stmt = stmt.where(Transaction.ticker == ticker.upper())
    return list(db.scalars(stmt).all())


def create(db: Session, **kwargs) -> Transaction:
    txn = Transaction(**kwargs)
    db.add(txn)
    db.commit()
    db.refresh(txn)
    return txn


def get_by_id(db: Session, txn_id: int) -> Transaction | None:
    return db.get(Transaction, txn_id)


def delete(db: Session, txn: Transaction) -> None:
    db.delete(txn)
    db.commit()
