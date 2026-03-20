from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.report import Report


def get_all(db: Session) -> list[Report]:
    return list(db.scalars(select(Report).order_by(Report.generated_at.desc())).all())


def get_by_id(db: Session, report_id: int) -> Report | None:
    return db.get(Report, report_id)


def create(db: Session, **kwargs) -> Report:
    report = Report(**kwargs)
    db.add(report)
    db.commit()
    db.refresh(report)
    return report
