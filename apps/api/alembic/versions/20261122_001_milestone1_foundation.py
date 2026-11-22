from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "20261122_001"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "users",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column("email", sa.String(length=320), nullable=False, unique=True),
        sa.Column("password_hash", sa.String(length=255), nullable=False),
        sa.Column("mfa_enabled", sa.Boolean(), nullable=False, server_default=sa.text("false")),
        sa.Column("status", sa.String(length=32), nullable=False, server_default="active"),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("now()")),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("now()")),
    )

    op.create_table(
        "user_sessions",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column("owner_user_id", sa.Uuid(), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("session_fingerprint_hash", sa.String(length=128), nullable=False),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("revoked_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("mfa_verified_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("now()")),
    )

    op.create_table(
        "mfa_credentials",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column("owner_user_id", sa.Uuid(), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("credential_type", sa.String(length=32), nullable=False),
        sa.Column("credential_hash", sa.String(length=255), nullable=False),
        sa.Column("enabled", sa.Boolean(), nullable=False, server_default=sa.text("true")),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("now()")),
    )

    op.create_table(
        "audit_events",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column("owner_user_id", sa.Uuid(), sa.ForeignKey("users.id", ondelete="SET NULL"), nullable=True),
        sa.Column("actor_id", sa.Uuid(), nullable=True),
        sa.Column("event_type", sa.String(length=128), nullable=False),
        sa.Column("entity_type", sa.String(length=128), nullable=False),
        sa.Column("entity_id", sa.Uuid(), nullable=False),
        sa.Column("payload_hash", sa.String(length=128), nullable=False),
        sa.Column("trace_id", sa.String(length=128), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("now()")),
    )

    op.create_table(
        "instruments",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column("symbol", sa.String(length=32), nullable=False, unique=True),
        sa.Column("exchange", sa.String(length=16), nullable=False),
        sa.Column("instrument_type", sa.String(length=32), nullable=False),
        sa.Column("currency", sa.String(length=8), nullable=False, server_default="INR"),
        sa.Column("active", sa.Boolean(), nullable=False, server_default=sa.text("true")),
        sa.Column("metadata", sa.JSON(), nullable=False, server_default=sa.text("'{}'::json")),
    )

    op.create_table(
        "market_bars",
        sa.Column("instrument_id", sa.Uuid(), sa.ForeignKey("instruments.id", ondelete="CASCADE"), primary_key=True),
        sa.Column("timeframe", sa.String(length=8), primary_key=True),
        sa.Column("bar_start", sa.DateTime(timezone=True), primary_key=True),
        sa.Column("bar_end", sa.DateTime(timezone=True), nullable=False),
        sa.Column("open", sa.Numeric(18, 4), nullable=False),
        sa.Column("high", sa.Numeric(18, 4), nullable=False),
        sa.Column("low", sa.Numeric(18, 4), nullable=False),
        sa.Column("close", sa.Numeric(18, 4), nullable=False),
        sa.Column("volume", sa.BigInteger(), nullable=False),
        sa.Column("provider", sa.String(length=64), nullable=False),
        sa.Column("provider_timestamp", sa.DateTime(timezone=True), nullable=False),
        sa.Column("retrieval_timestamp", sa.DateTime(timezone=True), nullable=False),
        sa.Column("data_origin", sa.String(length=16), nullable=False, server_default="MOCK"),
        sa.CheckConstraint("timeframe = '5m'", name="ck_market_bars_timeframe_5m"),
        sa.CheckConstraint("bar_end > bar_start", name="ck_market_bars_positive_duration"),
        sa.CheckConstraint(
            "high >= low AND high >= open AND high >= close AND low <= open AND low <= close",
            name="ck_market_bars_ohlc_range",
        ),
        sa.CheckConstraint("volume >= 0", name="ck_market_bars_nonnegative_volume"),
        sa.CheckConstraint("data_origin = 'MOCK'", name="ck_market_bars_mock_only"),
    )

    op.create_table(
        "option_contracts",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column("instrument_id", sa.Uuid(), sa.ForeignKey("instruments.id", ondelete="CASCADE"), nullable=False),
        sa.Column("symbol", sa.String(length=64), nullable=False, unique=True),
        sa.Column("expiry", sa.Date(), nullable=False),
        sa.Column("strike", sa.Numeric(18, 4), nullable=False),
        sa.Column("option_type", sa.String(length=2), nullable=False),
        sa.Column("lot_size", sa.Integer(), nullable=False),
        sa.Column("tick_size", sa.Numeric(18, 4), nullable=False),
        sa.CheckConstraint("option_type IN ('CE', 'PE')", name="ck_option_contracts_type"),
        sa.CheckConstraint("strike > 0", name="ck_option_contracts_strike_positive"),
        sa.CheckConstraint("lot_size > 0", name="ck_option_contracts_lot_size_positive"),
        sa.CheckConstraint("tick_size > 0", name="ck_option_contracts_tick_size_positive"),
    )

    op.create_table(
        "option_chain_snapshots",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column("instrument_id", sa.Uuid(), sa.ForeignKey("instruments.id", ondelete="RESTRICT"), nullable=False),
        sa.Column("snapshot_timestamp", sa.DateTime(timezone=True), nullable=False),
        sa.Column("provider", sa.String(length=64), nullable=False),
        sa.Column("data_quality", sa.String(length=32), nullable=False),
        sa.Column("data_origin", sa.String(length=16), nullable=False, server_default="MOCK"),
        sa.CheckConstraint("data_origin = 'MOCK'", name="ck_option_chain_snapshots_mock_only"),
    )

    op.create_table(
        "option_chain_snapshot_rows",
        sa.Column("snapshot_id", sa.Uuid(), sa.ForeignKey("option_chain_snapshots.id", ondelete="CASCADE"), primary_key=True),
        sa.Column("option_contract_id", sa.Uuid(), sa.ForeignKey("option_contracts.id", ondelete="RESTRICT"), primary_key=True),
        sa.Column("ltp", sa.Numeric(18, 4), nullable=False),
        sa.Column("ltp_timestamp", sa.DateTime(timezone=True), nullable=False),
        sa.Column("bid", sa.Numeric(18, 4), nullable=False),
        sa.Column("ask", sa.Numeric(18, 4), nullable=False),
        sa.Column("bid_quantity", sa.BigInteger(), nullable=False),
        sa.Column("ask_quantity", sa.BigInteger(), nullable=False),
        sa.Column("volume", sa.BigInteger(), nullable=False),
        sa.Column("open_interest", sa.BigInteger(), nullable=False),
        sa.CheckConstraint("ltp >= 0 AND bid >= 0 AND ask >= 0", name="ck_option_snapshot_prices_nonnegative"),
        sa.CheckConstraint("ask >= bid", name="ck_option_snapshot_ask_gte_bid"),
        sa.CheckConstraint(
            "bid_quantity >= 0 AND ask_quantity >= 0 AND volume >= 0 AND open_interest >= 0",
            name="ck_option_snapshot_quantities_nonnegative",
        ),
    )

    op.execute("ALTER TABLE user_sessions ENABLE ROW LEVEL SECURITY")
    op.execute("ALTER TABLE mfa_credentials ENABLE ROW LEVEL SECURITY")
    op.execute("ALTER TABLE audit_events ENABLE ROW LEVEL SECURITY")

    op.execute("CREATE POLICY user_sessions_owner ON user_sessions USING (owner_user_id::text = current_setting('app.current_user_id', true)) WITH CHECK (owner_user_id::text = current_setting('app.current_user_id', true))")
    op.execute("CREATE POLICY mfa_credentials_owner ON mfa_credentials USING (owner_user_id::text = current_setting('app.current_user_id', true)) WITH CHECK (owner_user_id::text = current_setting('app.current_user_id', true))")
    op.execute("CREATE POLICY audit_events_owner ON audit_events USING (owner_user_id::text = current_setting('app.current_user_id', true)) WITH CHECK (owner_user_id::text = current_setting('app.current_user_id', true))")

    op.execute("GRANT USAGE ON SCHEMA public TO omnex")
    op.execute("GRANT SELECT, INSERT, UPDATE ON users TO omnex")
    op.execute("GRANT SELECT, INSERT, UPDATE, DELETE ON user_sessions, mfa_credentials TO omnex")
    op.execute("GRANT SELECT, INSERT ON audit_events TO omnex")
    op.execute("GRANT SELECT ON instruments, option_contracts TO omnex")
    op.execute("GRANT SELECT, INSERT, UPDATE ON market_bars TO omnex")
    op.execute("GRANT SELECT, INSERT, UPDATE, DELETE ON option_chain_snapshots, option_chain_snapshot_rows TO omnex")


def downgrade() -> None:
    op.drop_table("option_chain_snapshot_rows")
    op.drop_table("option_chain_snapshots")
    op.drop_table("option_contracts")
    op.drop_table("market_bars")
    op.drop_table("instruments")
    op.drop_table("audit_events")
    op.drop_table("mfa_credentials")
    op.drop_table("user_sessions")
    op.drop_table("users")
