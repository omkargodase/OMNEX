from datetime import date, datetime, timedelta, timezone

from app.modules.market_data.schemas import (
    Instrument,
    MarketBar,
    MarketMetadata,
    OptionChainRow,
    OptionChainSnapshot,
    OptionContract,
)


class MockMarketDataProvider:
    """Deterministic sample values with timestamps that remain explicitly mock."""

    _closes = {
        "NIFTY": [24820.0, 24834.5, 24851.0, 24843.5, 24867.0],
        "BANKNIFTY": [58920.0, 58934.5, 58951.0, 58943.5, 58967.0],
        "SENSEX": [82420.0, 82434.5, 82451.0, 82443.5, 82467.0],
    }
    _exchanges = {"NIFTY": "NSE", "BANKNIFTY": "NSE", "SENSEX": "BSE"}

    def list_instruments(self) -> list[Instrument]:
        return [
            Instrument(symbol=symbol, exchange=self._exchanges[symbol], instrument_type="INDEX")
            for symbol in self._closes
        ]

    @staticmethod
    def _metadata(now: datetime) -> MarketMetadata:
        return MarketMetadata(
            data_origin="MOCK",
            data_quality="SIMULATED",
            provider="OMNEX_MOCK_PROVIDER",
            provider_timestamp=now,
            retrieval_timestamp=now,
        )

    def list_bars(self, symbol: str, now: datetime | None = None) -> list[MarketBar]:
        closes = self._closes.get(symbol.upper())
        if closes is None:
            raise KeyError(symbol)

        retrieved_at = now or datetime.now(timezone.utc)
        current_minute = retrieved_at.replace(second=0, microsecond=0)
        latest_completed_end = current_minute - timedelta(minutes=current_minute.minute % 5)
        bars = []
        for index, close in enumerate(closes):
            bar_end = latest_completed_end - timedelta(minutes=(len(closes) - index - 1) * 5)
            bars.append(
                MarketBar(
                    instrument=symbol.upper(),
                    bar_start=bar_end - timedelta(minutes=5),
                    bar_end=bar_end,
                    open=close - 12,
                    high=close + 18,
                    low=close - 24,
                    close=close,
                    volume=125000 + index * 5000,
                    metadata=self._metadata(retrieved_at),
                )
            )
        return bars

    def options_chain(
        self, symbol: str, now: datetime | None = None
    ) -> OptionChainSnapshot:
        closes = self._closes.get(symbol.upper())
        if closes is None:
            raise KeyError(symbol)

        snapshot_time = now or datetime.now(timezone.utc)
        expiry: date = snapshot_time.date() + timedelta(days=30)
        at_the_money = int(round(closes[-1] / 50) * 50)
        rows = []
        for strike, option_type, ltp in (
            (at_the_money - 50, "CE", 118.5),
            (at_the_money + 50, "PE", 132.0),
        ):
            rows.append(
                OptionChainRow(
                    contract=OptionContract(
                        symbol=f"{symbol.upper()}-MOCK-{expiry.isoformat()}-{strike}-{option_type}",
                        expiry=expiry.isoformat(),
                        strike=strike,
                        option_type=option_type,
                    ),
                    ltp=ltp,
                    ltp_timestamp=snapshot_time,
                    bid=ltp - 0.5,
                    ask=ltp + 0.5,
                    bid_quantity=420,
                    ask_quantity=350,
                    volume=1250,
                    open_interest=85000,
                )
            )
        return OptionChainSnapshot(
            underlying=symbol.upper(),
            snapshot_timestamp=snapshot_time,
            metadata=self._metadata(snapshot_time),
            rows=rows,
        )


mock_market_data_provider = MockMarketDataProvider()
