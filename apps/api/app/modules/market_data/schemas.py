from datetime import datetime
from pydantic import BaseModel, Field


class MarketMetadata(BaseModel):
    data_origin: str = "MOCK"
    data_quality: str = "FRESH"
    provider: str = "OMNEX_MOCK_PROVIDER"
    provider_timestamp: datetime
    retrieval_timestamp: datetime


class Instrument(BaseModel):
    symbol: str
    exchange: str
    instrument_type: str


class MarketBar(BaseModel):
    instrument: str
    timeframe: str = "5m"
    bar_start: datetime
    bar_end: datetime
    open: float
    high: float
    low: float
    close: float
    volume: int
    metadata: MarketMetadata


class OptionContract(BaseModel):
    symbol: str
    expiry: str
    strike: float
    option_type: str = Field(pattern="^(CE|PE)$")


class OptionChainRow(BaseModel):
    contract: OptionContract
    ltp: float
    ltp_timestamp: datetime
    bid: float
    ask: float
    bid_quantity: int
    ask_quantity: int
    volume: int
    open_interest: int


class OptionChainSnapshot(BaseModel):
    underlying: str
    snapshot_timestamp: datetime
    metadata: MarketMetadata
    rows: list[OptionChainRow]
