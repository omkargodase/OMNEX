from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.modules.market_data.router import router as market_router
from app.modules.identity.router import router as identity_router

app = FastAPI(
    title=settings.app_name,
    version="0.1.0",
    description="OMNEX options intelligence and swing-trading research platform",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type", "X-CSRF-Token", "X-Trace-ID"],
)

app.include_router(market_router, prefix="/api/v1")
app.include_router(identity_router, prefix="/api/v1")


@app.get("/health")
async def health() -> dict:
    return {
        "status": "ok",
        "service": settings.app_name,
        "environment": settings.environment,
        "market_data": "MOCK" if settings.mock_market_data else "NOT_MOCK",
    }
