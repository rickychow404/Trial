from datetime import datetime

from sqlalchemy import Boolean, DateTime, ForeignKey, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class Report(Base):
    __tablename__ = "reports"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    portfolio_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("portfolios.id"), nullable=True)
    filename: Mapped[str] = mapped_column(String(255), nullable=False)
    file_path: Mapped[str] = mapped_column(String(500), nullable=False)
    report_type: Mapped[str] = mapped_column(String(50), nullable=False, default="NEWS_PDF")
    generated_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    emailed: Mapped[bool] = mapped_column(Boolean, default=False)
