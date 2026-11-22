from fastapi import APIRouter, HTTPException

from app.modules.market_data.schemas import (
    Instrument,
    MarketBar,
    OptionChainSnapshot,
)
from app.modules.market_data.provider import mock_market_data_provider
from app.modules.market_data.repository import (
    get_stored_bars,
    get_stored_option_chain,
    store_mock_bars,
    store_mock_option_chain,
)
from app.shared.database.engine import SessionLocal

router = APIRouter(tags=["market-data"])


@router.get("/instruments", response_model=list[Instrument])
async def list_instruments() -> list[Instrument]:
    return mock_market_data_provider.list_instruments()


@router.get("/instruments/{symbol}/bars", response_model=list[MarketBar])
async def mock_bars(symbol: str) -> list[MarketBar]:
    try:
        return mock_market_data_provider.list_bars(symbol)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail="Unknown mock instrument") from exc


@router.get("/options-chain/{symbol}", response_model=OptionChainSnapshot)
async def mock_options_chain(symbol: str) -> OptionChainSnapshot:
    try:
        return mock_market_data_provider.options_chain(symbol)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail="Unknown mock instrument") from exc


@router.post("/mock-data/instruments/{symbol}/bars", response_model=list[MarketBar])
async def capture_mock_bars(symbol: str) -> list[MarketBar]:
    async with SessionLocal() as session:
        return await store_mock_bars(session, symbol)


@router.get("/stored-market-data/instruments/{symbol}/bars", response_model=list[MarketBar])
async def stored_mock_bars(symbol: str, limit: int = 500) -> list[MarketBar]:
    if not 1 <= limit <= 5000:
        raise HTTPException(status_code=422, detail="limit must be between 1 and 5000")
    async with SessionLocal() as session:
        return await get_stored_bars(session, symbol, limit)


@router.post("/mock-data/options-chain/{symbol}", status_code=201)
async def capture_mock_option_chain(symbol: str) -> dict[str, str]:
    async with SessionLocal() as session:
        snapshot_id = await store_mock_option_chain(session, symbol)
        return {"snapshot_id": str(snapshot_id), "data_origin": "MOCK"}


@router.get("/stored-market-data/options-chain/{symbol}", response_model=OptionChainSnapshot)
async def stored_mock_option_chain(symbol: str) -> OptionChainSnapshot:
    async with SessionLocal() as session:
        return await get_stored_option_chain(session, symbol)
