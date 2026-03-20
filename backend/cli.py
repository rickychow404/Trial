#!/usr/bin/env python3
"""CLI for scheduled tasks (cron jobs).

Usage:
    python cli.py generate-news-pdf [--portfolio-id ID] [--email]

Cron example (7:00 AM HKT = 23:00 UTC):
    0 23 * * * cd /path/to/backend && python cli.py generate-news-pdf --email
"""
import argparse
import sys

from app.database import Base, SessionLocal, engine
from app.services.report import generate_news_pdf


def main():
    parser = argparse.ArgumentParser(description="Portfolio Manager CLI")
    subparsers = parser.add_subparsers(dest="command")

    pdf_parser = subparsers.add_parser("generate-news-pdf", help="Generate daily news PDF report")
    pdf_parser.add_argument("--portfolio-id", type=int, default=None, help="Portfolio ID (all if omitted)")
    pdf_parser.add_argument("--email", action="store_true", help="Send report via email")

    args = parser.parse_args()

    if args.command == "generate-news-pdf":
        Base.metadata.create_all(bind=engine)
        db = SessionLocal()
        try:
            report = generate_news_pdf(db, portfolio_id=args.portfolio_id, send_email=args.email)
            print(f"Report generated: {report.filename}")
            print(f"Path: {report.file_path}")
            if report.emailed:
                print("Email sent successfully.")
        except Exception as e:
            print(f"Error: {e}", file=sys.stderr)
            sys.exit(1)
        finally:
            db.close()
    else:
        parser.print_help()
        sys.exit(1)


if __name__ == "__main__":
    main()
