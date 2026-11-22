from datetime import datetime, timedelta, timezone
from fastapi import APIRouter

from app.modules.market_data.schemas import (
    Instrument,
    MarketBar,
    MarketMetadata,
    OptionChainRow,
    OptionChainSnapshot,
    OptionContract,
)

router = APIRouter(tags=["market-data"])


def mock_metadata() -> MarketMetadata:
    now = datetime.now(timezone.utc)
    return MarketMetadata(provider_timestamp=now, retrieval_timestamp=now)


@router.get("/instruments", response_model=list[Instrument])
async def list_instruments() -> list[Instrument]:
    return [
        Instrument(symbol="NIFTY", exchange="NSE", instrument_type="INDEX"),
        Instrument(symbol="BANKNIFTY", exchange="NSE", instrument_type="INDEX"),
        Instrument(symbol="SENSEX", exchange="BSE", instrument_type="INDEX"),
    ]


@router.get("/instruments/{symbol}/bars", response_model=list[MarketBar])
async def mock_bars(symbol: str) -> list[MarketBar]:
    now = datetime.now(timezone.utc).replace(second=0, microsecond=0)
    closes = [24820.0, 24834.5, 24851.0, 24843.5, 24867.0]
    bars = []
    for index, close in enumerate(closes):
        bar_end = now - timedelta(minutes=(4 - index) * 5)
        bars.append(MarketBar(
            instrument=symbol,
            bar_start=bar_end - timedelta(minutes=5),
            bar_end=bar_end,
            open=close - 12,
            high=close + 18,
            low=close - 24,
            close=close,
            volume=125000 + index * 5000,
            metadata=mock_metadata(),
        ))
    return bars


@router.get("/options-chain/{symbol}", response_model=OptionChainSnapshot)
async def mock_options_chain(symbol: str) -> OptionChainSnapshot:
    now = datetime.now(timezone.utc)
    rows = []
    for strike, option_type in [(24800, "CE"), (24850, "PE")]:
        contract = OptionContract(
            symbol=f"{symbol}26NOV252{strike}{option_type}",
            expiry="2025-11-27",
            strike=strike,
            option_type=option_type,
        )
        rows.append(OptionChainRow(
            contract=contract,
            ltp=118.5 if option_type == "CE" else 132.0,
            ltp_timestamp=now,
            bid=118.0 if option_type == "CE" else 131.5,
            ask=119.0 if option_type == "CE" else 132.5,
            bid_quantity=420,
            ask_quantity=350,
            volume=1250,
            open_interest=85000,
        ))
    return OptionChainSnapshot(
        underlying=symbol,
        snapshot_timestamp=now,
        metadata=mock_metadata(),
        rows=rows,
    )
