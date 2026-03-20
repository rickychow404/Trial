from pathlib import Path

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    DATABASE_URL: str = "sqlite:///./portfolio.db"
    REPORTS_DIR: str = str(Path(__file__).resolve().parent.parent.parent / "reports")
    CACHE_TTL_SECONDS: int = 300

    # Optional SMTP settings for email delivery
    SMTP_HOST: str = ""
    SMTP_PORT: int = 587
    SMTP_USER: str = ""
    SMTP_PASSWORD: str = ""
    SMTP_RECIPIENT: str = ""
    SMTP_ENABLED: bool = False

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8"}


settings = Settings()
