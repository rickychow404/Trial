from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from app.database import get_db
from app.repositories import report as report_repo
from app.schemas.report import ReportRead
from app.services import report as report_service

router = APIRouter(prefix="/api/reports", tags=["reports"])


@router.post("/news-pdf", response_model=ReportRead, status_code=201)
def generate_news_pdf(
    portfolio_id: int | None = Query(None),
    email: bool = Query(False),
    db: Session = Depends(get_db),
):
    return report_service.generate_news_pdf(db, portfolio_id=portfolio_id, send_email=email)


@router.get("", response_model=list[ReportRead])
def list_reports(db: Session = Depends(get_db)):
    reports = report_repo.get_all(db)
    return [ReportRead.model_validate(r) for r in reports]


@router.get("/{report_id}/download")
def download_report(report_id: int, db: Session = Depends(get_db)):
    report = report_repo.get_by_id(db, report_id)
    if not report:
        raise HTTPException(status_code=404, detail="Report not found")

    file_path = Path(report.file_path)
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="Report file not found on disk")

    return FileResponse(
        path=str(file_path),
        filename=report.filename,
        media_type="application/pdf",
    )
