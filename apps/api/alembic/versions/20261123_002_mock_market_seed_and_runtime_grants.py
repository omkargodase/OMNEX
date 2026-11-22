from typing import Sequence, Union

from alembic import op

revision: str = "20261123_002"
down_revision: Union[str, None] = "20261122_001"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute(
        """
        INSERT INTO instruments (id, symbol, exchange, instrument_type, currency, active, metadata)
        VALUES
          ('11111111-1111-4111-8111-111111111111', 'NIFTY', 'NSE', 'INDEX', 'INR', true, '{"data_origin":"MOCK"}'::json),
          ('22222222-2222-4222-8222-222222222222', 'BANKNIFTY', 'NSE', 'INDEX', 'INR', true, '{"data_origin":"MOCK"}'::json),
          ('33333333-3333-4333-8333-333333333333', 'SENSEX', 'BSE', 'INDEX', 'INR', true, '{"data_origin":"MOCK"}'::json)
        ON CONFLICT (symbol) DO NOTHING
        """
    )
    op.execute("GRANT SELECT, INSERT ON option_contracts TO omnex")
    op.execute("GRANT SELECT, INSERT ON option_chain_snapshots, option_chain_snapshot_rows TO omnex")


def downgrade() -> None:
    # Market fixture rows and grants are deliberately retained on downgrade to avoid
    # removing application data or accidentally restoring more restrictive access.
    pass
