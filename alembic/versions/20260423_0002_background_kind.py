"""add background kind

Revision ID: 20260423_0002
Revises: 20260423_0001
Create Date: 2026-04-23 10:25:00
"""

from alembic import op
import sqlalchemy as sa


revision = "20260423_0002"
down_revision = "20260423_0001"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "backgrounds",
        sa.Column(
            "kind",
            sa.String(length=50),
            nullable=False,
            server_default="event_banner",
        ),
    )
    op.drop_index("ix_backgrounds_event_id_is_active", table_name="backgrounds")
    op.create_index(
        "ix_backgrounds_event_id_kind_is_active",
        "backgrounds",
        ["event_id", "kind", "is_active"],
        unique=False,
    )
    op.alter_column("backgrounds", "kind", server_default=None)


def downgrade() -> None:
    op.drop_index("ix_backgrounds_event_id_kind_is_active", table_name="backgrounds")
    op.create_index(
        "ix_backgrounds_event_id_is_active",
        "backgrounds",
        ["event_id", "is_active"],
        unique=False,
    )
    op.drop_column("backgrounds", "kind")
