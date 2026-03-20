from datetime import datetime

from pydantic import BaseModel, ConfigDict


class ReportGenerateRequest(BaseModel):
    portfolio_id: int | None = None
    send_email: bool = False


class ReportRead(BaseModel):
    id: int
    portfolio_id: int | None
    filename: str
    file_path: str
    report_type: str
    generated_at: datetime
    emailed: bool

    model_config = ConfigDict(from_attributes=True)
