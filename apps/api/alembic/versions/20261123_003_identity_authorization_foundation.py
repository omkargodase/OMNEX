from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "20261123_003"
down_revision: Union[str, None] = "20261123_002"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column("mfa_credentials", sa.Column("secret_encrypted", sa.Text(), nullable=True))

    op.create_table(
        "roles",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column("name", sa.String(64), nullable=False, unique=True),
    )
    op.create_table(
        "permissions",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column("name", sa.String(128), nullable=False, unique=True),
    )
    op.create_table(
        "role_permissions",
        sa.Column("role_id", sa.Uuid(), sa.ForeignKey("roles.id", ondelete="CASCADE"), primary_key=True),
        sa.Column("permission_id", sa.Uuid(), sa.ForeignKey("permissions.id", ondelete="CASCADE"), primary_key=True),
    )
    op.create_table(
        "user_roles",
        sa.Column("owner_user_id", sa.Uuid(), sa.ForeignKey("users.id", ondelete="CASCADE"), primary_key=True),
        sa.Column("role_id", sa.Uuid(), sa.ForeignKey("roles.id", ondelete="RESTRICT"), primary_key=True),
        sa.Column("assigned_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("now()")),
        sa.Column("assigned_by", sa.Uuid(), nullable=True),
    )
    op.execute("ALTER TABLE user_roles ENABLE ROW LEVEL SECURITY")
    op.execute(
        "CREATE POLICY user_roles_owner ON user_roles "
        "USING (owner_user_id::text = current_setting('app.current_user_id', true)) "
        "WITH CHECK (owner_user_id::text = current_setting('app.current_user_id', true))"
    )

    op.execute(
        """
        INSERT INTO roles (id, name) VALUES
          ('44444444-4444-4444-8444-444444444444', 'user'),
          ('55555555-5555-4555-8555-555555555555', 'admin')
        """
    )
    op.execute(
        """
        INSERT INTO permissions (id, name) VALUES
          ('66666666-6666-4666-8666-666666666661', 'profile:read'),
          ('66666666-6666-4666-8666-666666666662', 'market:read'),
          ('66666666-6666-4666-8666-666666666663', 'account:manage'),
          ('66666666-6666-4666-8666-666666666664', 'admin:manage')
        """
    )
    op.execute(
        """
        INSERT INTO role_permissions (role_id, permission_id)
        SELECT '44444444-4444-4444-8444-444444444444', id FROM permissions
        WHERE name IN ('profile:read', 'market:read', 'account:manage')
        """
    )
    op.execute(
        """
        INSERT INTO role_permissions (role_id, permission_id)
        SELECT '55555555-5555-4555-8555-555555555555', id FROM permissions
        """
    )

    op.execute("GRANT SELECT ON roles, permissions, role_permissions TO omnex")
    op.execute("GRANT SELECT, INSERT, DELETE ON user_roles TO omnex")
    op.execute("GRANT UPDATE ON mfa_credentials TO omnex")


def downgrade() -> None:
    op.drop_table("user_roles")
    op.drop_table("role_permissions")
    op.drop_table("permissions")
    op.drop_table("roles")
    op.drop_column("mfa_credentials", "secret_encrypted")
