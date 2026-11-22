from datetime import datetime, timezone
from uuid import NAMESPACE_URL, UUID, uuid4, uuid5

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.market_data.models import (
    InstrumentModel,
    MarketBarModel,
    OptionChainSnapshotModel,
    OptionChainSnapshotRowModel,
    OptionContractModel,
)
from app.modules.market_data.provider import mock_market_data_provider
from app.modules.market_data.schemas import (
    MarketBar,
    MarketMetadata,
    OptionChainRow,
    OptionChainSnapshot,
    OptionContract,
)


async def store_mock_bars(session: AsyncSession, symbol: str) -> list[MarketBar]:
    normalized = symbol.upper()
    try:
        bars = mock_market_data_provider.list_bars(normalized)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail="Unknown mock instrument") from exc

    instrument = await session.scalar(select(InstrumentModel).where(InstrumentModel.symbol == normalized))
    if instrument is None:
        raise HTTPException(status_code=409, detail="Mock instrument seed is unavailable; apply database migrations")

    values = [
        {
            "instrument_id": instrument.id,
            "timeframe": bar.timeframe,
            "bar_start": bar.bar_start,
            "bar_end": bar.bar_end,
            "open": bar.open,
            "high": bar.high,
            "low": bar.low,
            "close": bar.close,
            "volume": bar.volume,
            "provider": bar.metadata.provider,
            "provider_timestamp": bar.metadata.provider_timestamp,
            "retrieval_timestamp": bar.metadata.retrieval_timestamp,
            "data_origin": "MOCK",
        }
        for bar in bars
    ]
    statement = insert(MarketBarModel).values(values)
    statement = statement.on_conflict_do_update(
        index_elements=["instrument_id", "timeframe", "bar_start"],
        set_={key: getattr(statement.excluded, key) for key in (
            "bar_end", "open", "high", "low", "close", "volume", "provider",
            "provider_timestamp", "retrieval_timestamp", "data_origin",
        )},
    )
    await session.execute(statement)
    await session.commit()
    return bars


async def get_stored_bars(session: AsyncSession, symbol: str, limit: int = 500) -> list[MarketBar]:
    instrument = await session.scalar(select(InstrumentModel).where(InstrumentModel.symbol == symbol.upper()))
    if instrument is None:
        raise HTTPException(status_code=404, detail="Unknown mock instrument")

    result = await session.scalars(
        select(MarketBarModel)
        .where(MarketBarModel.instrument_id == instrument.id, MarketBarModel.timeframe == "5m")
        .order_by(MarketBarModel.bar_start.desc())
        .limit(limit)
    )
    return [
        MarketBar(
            instrument=symbol.upper(), timeframe=bar.timeframe,
            bar_start=bar.bar_start, bar_end=bar.bar_end,
            open=float(bar.open), high=float(bar.high), low=float(bar.low), close=float(bar.close),
            volume=bar.volume,
            metadata=MarketMetadata(
                data_origin=bar.data_origin, data_quality="SIMULATED", provider=bar.provider,
                provider_timestamp=bar.provider_timestamp, retrieval_timestamp=bar.retrieval_timestamp,
            ),
        )
        for bar in reversed(result.all())
    ]


async def store_mock_option_chain(session: AsyncSession, symbol: str) -> UUID:
    normalized = symbol.upper()
    try:
        snapshot = mock_market_data_provider.options_chain(normalized)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail="Unknown mock instrument") from exc

    instrument = await session.scalar(select(InstrumentModel).where(InstrumentModel.symbol == normalized))
    if instrument is None:
        raise HTTPException(status_code=409, detail="Mock instrument seed is unavailable; apply database migrations")

    contracts = []
    rows = []
    for row in snapshot.rows:
        contract_id = uuid5(NAMESPACE_URL, f"omnex:mock-option:{row.contract.symbol}")
        contracts.append({
            "id": contract_id,
            "instrument_id": instrument.id,
            "symbol": row.contract.symbol,
            "expiry": datetime.fromisoformat(row.contract.expiry).date(),
            "strike": row.contract.strike,
            "option_type": row.contract.option_type,
            "lot_size": 1,
            "tick_size": 0.05,
        })
        rows.append((contract_id, row))

    await session.execute(insert(OptionContractModel).values(contracts).on_conflict_do_nothing(index_elements=["symbol"]))
    snapshot_id = uuid4()
    session.add(OptionChainSnapshotModel(
        id=snapshot_id,
        instrument_id=instrument.id,
        snapshot_timestamp=snapshot.snapshot_timestamp,
        provider=snapshot.metadata.provider,
        data_quality=snapshot.metadata.data_quality,
        data_origin="MOCK",
    ))
    await session.flush()
    session.add_all([
        OptionChainSnapshotRowModel(
            snapshot_id=snapshot_id,
            option_contract_id=contract_id,
            ltp=row.ltp,
            ltp_timestamp=row.ltp_timestamp,
            bid=row.bid,
            ask=row.ask,
            bid_quantity=row.bid_quantity,
            ask_quantity=row.ask_quantity,
            volume=row.volume,
            open_interest=row.open_interest,
        )
        for contract_id, row in rows
    ])
    await session.commit()
    return snapshot_id


async def get_stored_option_chain(session: AsyncSession, symbol: str) -> OptionChainSnapshot:
    normalized = symbol.upper()
    instrument = await session.scalar(select(InstrumentModel).where(InstrumentModel.symbol == normalized))
    if instrument is None:
        raise HTTPException(status_code=404, detail="Unknown mock instrument")
    snapshot = await session.scalar(
        select(OptionChainSnapshotModel)
        .where(OptionChainSnapshotModel.instrument_id == instrument.id)
        .order_by(OptionChainSnapshotModel.snapshot_timestamp.desc())
        .limit(1)
    )
    if snapshot is None:
        raise HTTPException(status_code=404, detail="No stored mock options-chain snapshot")

    result = await session.execute(
        select(OptionChainSnapshotRowModel, OptionContractModel)
        .join(OptionContractModel, OptionContractModel.id == OptionChainSnapshotRowModel.option_contract_id)
        .where(OptionChainSnapshotRowModel.snapshot_id == snapshot.id)
        .order_by(OptionContractModel.strike, OptionContractModel.option_type)
    )
    rows = [
        OptionChainRow(
            contract=OptionContract(
                symbol=contract.symbol, expiry=contract.expiry.isoformat(),
                strike=float(contract.strike), option_type=contract.option_type,
            ),
            ltp=float(quote.ltp), ltp_timestamp=quote.ltp_timestamp,
            bid=float(quote.bid), ask=float(quote.ask),
            bid_quantity=quote.bid_quantity, ask_quantity=quote.ask_quantity,
            volume=quote.volume, open_interest=quote.open_interest,
        )
        for quote, contract in result.all()
    ]
    return OptionChainSnapshot(
        underlying=normalized,
        snapshot_timestamp=snapshot.snapshot_timestamp,
        metadata=MarketMetadata(
            data_origin=snapshot.data_origin,
            data_quality=snapshot.data_quality,
            provider=snapshot.provider,
            provider_timestamp=snapshot.snapshot_timestamp,
            retrieval_timestamp=datetime.now(timezone.utc),
        ),
        rows=rows,
    )
