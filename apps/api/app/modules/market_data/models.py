from datetime import date, datetime
from decimal import Decimal
from uuid import UUID

from sqlalchemy import (
    BigInteger,
    Boolean,
    CheckConstraint,
    Date,
    DateTime,
    ForeignKey,
    Integer,
    JSON,
    Numeric,
    String,
    Uuid,
    text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.shared.database.base import Base


class InstrumentModel(Base):
    __tablename__ = "instruments"

    id: Mapped[UUID] = mapped_column(Uuid, primary_key=True)
    symbol: Mapped[str] = mapped_column(String(32), unique=True, nullable=False)
    exchange: Mapped[str] = mapped_column(String(16), nullable=False)
    instrument_type: Mapped[str] = mapped_column(String(32), nullable=False)
    currency: Mapped[str] = mapped_column(String(8), nullable=False, server_default="INR")
    active: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text("true"))
    metadata_json: Mapped[dict] = mapped_column(
        "metadata", JSON, nullable=False, server_default=text("'{}'::json")
    )


class MarketBarModel(Base):
    __tablename__ = "market_bars"
    __table_args__ = (
        CheckConstraint("timeframe = '5m'", name="ck_market_bars_timeframe_5m"),
        CheckConstraint("bar_end > bar_start", name="ck_market_bars_positive_duration"),
        CheckConstraint(
            "high >= low AND high >= open AND high >= close AND low <= open AND low <= close",
            name="ck_market_bars_ohlc_range",
        ),
        CheckConstraint("volume >= 0", name="ck_market_bars_nonnegative_volume"),
        CheckConstraint("data_origin = 'MOCK'", name="ck_market_bars_mock_only"),
    )

    instrument_id: Mapped[UUID] = mapped_column(
        Uuid, ForeignKey("instruments.id", ondelete="CASCADE"), primary_key=True
    )
    timeframe: Mapped[str] = mapped_column(String(8), primary_key=True)
    bar_start: Mapped[datetime] = mapped_column(DateTime(timezone=True), primary_key=True)
    bar_end: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    open: Mapped[Decimal] = mapped_column(Numeric(18, 4), nullable=False)
    high: Mapped[Decimal] = mapped_column(Numeric(18, 4), nullable=False)
    low: Mapped[Decimal] = mapped_column(Numeric(18, 4), nullable=False)
    close: Mapped[Decimal] = mapped_column(Numeric(18, 4), nullable=False)
    volume: Mapped[int] = mapped_column(BigInteger, nullable=False)
    provider: Mapped[str] = mapped_column(String(64), nullable=False)
    provider_timestamp: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    retrieval_timestamp: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    data_origin: Mapped[str] = mapped_column(String(16), nullable=False, server_default="MOCK")


class OptionContractModel(Base):
    __tablename__ = "option_contracts"
    __table_args__ = (
        CheckConstraint("option_type IN ('CE', 'PE')", name="ck_option_contracts_type"),
        CheckConstraint("strike > 0", name="ck_option_contracts_strike_positive"),
        CheckConstraint("lot_size > 0", name="ck_option_contracts_lot_size_positive"),
        CheckConstraint("tick_size > 0", name="ck_option_contracts_tick_size_positive"),
    )

    id: Mapped[UUID] = mapped_column(Uuid, primary_key=True)
    instrument_id: Mapped[UUID] = mapped_column(
        Uuid, ForeignKey("instruments.id", ondelete="CASCADE"), nullable=False
    )
    symbol: Mapped[str] = mapped_column(String(64), unique=True, nullable=False)
    expiry: Mapped[date] = mapped_column(Date, nullable=False)
    strike: Mapped[Decimal] = mapped_column(Numeric(18, 4), nullable=False)
    option_type: Mapped[str] = mapped_column(String(2), nullable=False)
    lot_size: Mapped[int] = mapped_column(Integer, nullable=False)
    tick_size: Mapped[Decimal] = mapped_column(Numeric(18, 4), nullable=False)


class OptionChainSnapshotModel(Base):
    __tablename__ = "option_chain_snapshots"
    __table_args__ = (
        CheckConstraint("data_origin = 'MOCK'", name="ck_option_chain_snapshots_mock_only"),
    )

    id: Mapped[UUID] = mapped_column(Uuid, primary_key=True)
    instrument_id: Mapped[UUID] = mapped_column(
        Uuid, ForeignKey("instruments.id", ondelete="RESTRICT"), nullable=False
    )
    snapshot_timestamp: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    provider: Mapped[str] = mapped_column(String(64), nullable=False)
    data_quality: Mapped[str] = mapped_column(String(32), nullable=False)
    data_origin: Mapped[str] = mapped_column(String(16), nullable=False, server_default="MOCK")
    rows: Mapped[list["OptionChainSnapshotRowModel"]] = relationship(
        back_populates="snapshot", cascade="all, delete-orphan"
    )


class OptionChainSnapshotRowModel(Base):
    __tablename__ = "option_chain_snapshot_rows"
    __table_args__ = (
        CheckConstraint("ltp >= 0 AND bid >= 0 AND ask >= 0", name="ck_option_snapshot_prices_nonnegative"),
        CheckConstraint("ask >= bid", name="ck_option_snapshot_ask_gte_bid"),
        CheckConstraint(
            "bid_quantity >= 0 AND ask_quantity >= 0 AND volume >= 0 AND open_interest >= 0",
            name="ck_option_snapshot_quantities_nonnegative",
        ),
    )

    snapshot_id: Mapped[UUID] = mapped_column(
        Uuid, ForeignKey("option_chain_snapshots.id", ondelete="CASCADE"), primary_key=True
    )
    option_contract_id: Mapped[UUID] = mapped_column(
        Uuid, ForeignKey("option_contracts.id", ondelete="RESTRICT"), primary_key=True
    )
    ltp: Mapped[Decimal] = mapped_column(Numeric(18, 4), nullable=False)
    ltp_timestamp: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    bid: Mapped[Decimal] = mapped_column(Numeric(18, 4), nullable=False)
    ask: Mapped[Decimal] = mapped_column(Numeric(18, 4), nullable=False)
    bid_quantity: Mapped[int] = mapped_column(BigInteger, nullable=False)
    ask_quantity: Mapped[int] = mapped_column(BigInteger, nullable=False)
    volume: Mapped[int] = mapped_column(BigInteger, nullable=False)
    open_interest: Mapped[int] = mapped_column(BigInteger, nullable=False)
    snapshot: Mapped[OptionChainSnapshotModel] = relationship(back_populates="rows")
