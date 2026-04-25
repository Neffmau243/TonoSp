"""initial schema

Revision ID: 20260423_0001
Revises:
Create Date: 2026-04-23 00:20:00
"""

from alembic import op
import sqlalchemy as sa


revision = "20260423_0001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "admins",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("username", sa.String(length=50), nullable=False),
        sa.Column("password_hash", sa.String(length=255), nullable=False),
        sa.Column("full_name", sa.String(length=120), nullable=True),
        sa.Column("is_active", sa.Boolean(), nullable=False),
        sa.Column("created_at", sa.DateTime(), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), server_default=sa.func.now(), nullable=False),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_admins")),
    )
    op.create_index(op.f("ix_admins_username"), "admins", ["username"], unique=True)

    op.create_table(
        "events",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("name", sa.String(length=150), nullable=False),
        sa.Column("slug", sa.String(length=160), nullable=False),
        sa.Column("tipo_evento", sa.String(length=100), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("fecha_evento", sa.DateTime(), nullable=True),
        sa.Column("ubicacion", sa.String(length=255), nullable=True),
        sa.Column("is_public", sa.Boolean(), nullable=False),
        sa.Column("created_by_admin_id", sa.Integer(), nullable=True),
        sa.Column("created_at", sa.DateTime(), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(
            ["created_by_admin_id"],
            ["admins.id"],
            name=op.f("fk_events_created_by_admin_id_admins"),
            ondelete="SET NULL",
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_events")),
    )
    op.create_index(op.f("ix_events_created_by_admin_id"), "events", ["created_by_admin_id"], unique=False)
    op.create_index(op.f("ix_events_slug"), "events", ["slug"], unique=True)
    op.create_index("ix_events_tipo_evento", "events", ["tipo_evento"], unique=False)

    op.create_table(
        "backgrounds",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("event_id", sa.Integer(), nullable=False),
        sa.Column("uploaded_by_admin_id", sa.Integer(), nullable=True),
        sa.Column("name", sa.String(length=150), nullable=False),
        sa.Column("image_url", sa.String(length=500), nullable=False),
        sa.Column("cloudinary_public_id", sa.String(length=255), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False),
        sa.Column("created_at", sa.DateTime(), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(
            ["event_id"],
            ["events.id"],
            name=op.f("fk_backgrounds_event_id_events"),
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["uploaded_by_admin_id"],
            ["admins.id"],
            name=op.f("fk_backgrounds_uploaded_by_admin_id_admins"),
            ondelete="SET NULL",
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_backgrounds")),
        sa.UniqueConstraint("cloudinary_public_id", name=op.f("uq_backgrounds_cloudinary_public_id")),
    )
    op.create_index(op.f("ix_backgrounds_event_id"), "backgrounds", ["event_id"], unique=False)
    op.create_index("ix_backgrounds_event_id_is_active", "backgrounds", ["event_id", "is_active"], unique=False)

    op.create_table(
        "guests",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("event_id", sa.Integer(), nullable=False),
        sa.Column("nombre", sa.String(length=100), nullable=False),
        sa.Column("apellido", sa.String(length=100), nullable=False),
        sa.Column("fecha_nacimiento", sa.Date(), nullable=False),
        sa.Column("numero", sa.String(length=30), nullable=False),
        sa.Column("genero", sa.String(length=20), nullable=False),
        sa.Column("dni", sa.String(length=20), nullable=False),
        sa.Column("ticket_code", sa.String(length=64), nullable=True),
        sa.Column("ticket_url", sa.String(length=500), nullable=True),
        sa.Column("registered_at", sa.DateTime(), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(
            ["event_id"],
            ["events.id"],
            name=op.f("fk_guests_event_id_events"),
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_guests")),
        sa.UniqueConstraint("event_id", "dni", name=op.f("uq_guests_event_id")),
        sa.UniqueConstraint("ticket_code", name=op.f("uq_guests_ticket_code")),
    )
    op.create_index(op.f("ix_guests_dni"), "guests", ["dni"], unique=False)
    op.create_index(op.f("ix_guests_event_id"), "guests", ["event_id"], unique=False)
    op.create_index("ix_guests_event_id_registered_at", "guests", ["event_id", "registered_at"], unique=False)


def downgrade() -> None:
    op.drop_index("ix_guests_event_id_registered_at", table_name="guests")
    op.drop_index(op.f("ix_guests_event_id"), table_name="guests")
    op.drop_index(op.f("ix_guests_dni"), table_name="guests")
    op.drop_table("guests")

    op.drop_index("ix_backgrounds_event_id_is_active", table_name="backgrounds")
    op.drop_index(op.f("ix_backgrounds_event_id"), table_name="backgrounds")
    op.drop_table("backgrounds")

    op.drop_index("ix_events_tipo_evento", table_name="events")
    op.drop_index(op.f("ix_events_slug"), table_name="events")
    op.drop_index(op.f("ix_events_created_by_admin_id"), table_name="events")
    op.drop_table("events")

    op.drop_index(op.f("ix_admins_username"), table_name="admins")
    op.drop_table("admins")
