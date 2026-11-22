from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from app.config import settings
from app.shared.database.engine import engine
from app.shared.request_tracing import RequestTracingMiddleware
from app.modules.market_data.router import router as market_router
from app.modules.identity.router import router as identity_router

fastapi_app = FastAPI(
    title=settings.app_name,
    version="0.1.0",
    description="OMNEX options intelligence and swing-trading research platform",
)

fastapi_app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type", "X-CSRF-Token", "X-Trace-ID"],
    expose_headers=["X-Trace-ID"],
)

fastapi_app.include_router(market_router, prefix="/api/v1")
fastapi_app.include_router(identity_router, prefix="/api/v1")


async def database_connection_status() -> str:
    try:
        async with engine.connect() as connection:
            await connection.execute(text("SELECT 1"))
    except (SQLAlchemyError, OSError, TimeoutError):
        return "DISCONNECTED"
    return "CONNECTED"


@fastapi_app.get("/health")
async def health() -> dict:
    database_status = await database_connection_status()

    return {
        "status": "ok",
        "backend": "CONNECTED",
        "database": database_status,
        "service": settings.app_name,
        "environment": settings.environment,
        "market_data": "MOCK",
        "market_data_provider": "NOT_CONFIGURED",
    }


app = RequestTracingMiddleware(fastapi_app)
