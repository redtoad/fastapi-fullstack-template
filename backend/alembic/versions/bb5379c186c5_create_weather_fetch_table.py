"""create_weather_fetch_table

Revision ID: bb5379c186c5
Revises: f79f58134025
Create Date: 2026-05-29 00:00:00.000000

"""
import sqlalchemy as sa
import sqlmodel.sql.sqltypes
from alembic import op

revision = "bb5379c186c5"
down_revision = "f79f58134025"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "weather_fetch",
        sa.Column("city", sqlmodel.sql.sqltypes.AutoString(), nullable=False),
        sa.Column("country", sqlmodel.sql.sqltypes.AutoString(), nullable=False),
        sa.Column("condition", sqlmodel.sql.sqltypes.AutoString(), nullable=False),
        sa.Column("icon", sqlmodel.sql.sqltypes.AutoString(), nullable=False),
        sa.Column("temp_c", sa.Float(), nullable=False),
        sa.Column("feels_like_c", sa.Float(), nullable=False),
        sa.Column("temp_min_c", sa.Float(), nullable=False),
        sa.Column("temp_max_c", sa.Float(), nullable=False),
        sa.Column("humidity", sa.Integer(), nullable=False),
        sa.Column("wind_kph", sa.Float(), nullable=False),
        sa.Column("sunrise", sa.Integer(), nullable=False),
        sa.Column("sunset", sa.Integer(), nullable=False),
        sa.Column("lat", sa.Float(), nullable=False),
        sa.Column("lon", sa.Float(), nullable=False),
        sa.Column("fetched_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("city", "country"),
    )


def downgrade() -> None:
    op.drop_table("weather_fetch")
