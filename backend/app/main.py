from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.database import Base, engine
from app.routes import analytics, market, portfolios, rebalancing, reports, transactions


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    Path(settings.REPORTS_DIR).mkdir(parents=True, exist_ok=True)
    yield


app = FastAPI(title="Investment Portfolio Manager", version="0.1.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(portfolios.router)
app.include_router(transactions.router)
app.include_router(market.router)
app.include_router(analytics.router)
app.include_router(rebalancing.router)
app.include_router(reports.router)
