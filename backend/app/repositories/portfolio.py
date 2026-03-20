from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.portfolio import Portfolio


def get_all(db: Session) -> list[Portfolio]:
    return list(db.scalars(select(Portfolio).order_by(Portfolio.created_at.desc())).all())


def get_by_id(db: Session, portfolio_id: int) -> Portfolio | None:
    return db.get(Portfolio, portfolio_id)


def create(db: Session, name: str, description: str | None = None) -> Portfolio:
    portfolio = Portfolio(name=name, description=description)
    db.add(portfolio)
    db.commit()
    db.refresh(portfolio)
    return portfolio


def update(db: Session, portfolio: Portfolio, name: str | None = None, description: str | None = None) -> Portfolio:
    if name is not None:
        portfolio.name = name
    if description is not None:
        portfolio.description = description
    db.commit()
    db.refresh(portfolio)
    return portfolio


def delete(db: Session, portfolio: Portfolio) -> None:
    db.delete(portfolio)
    db.commit()
