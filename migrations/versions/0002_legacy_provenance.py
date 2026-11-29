"""add legacy provenance without guessing a release

Revision ID: 0002
Revises: 0001
Create Date: 2026-11-29
"""
import sqlalchemy as sa
from alembic import op

revision = "0002"
down_revision = "0001"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("records", sa.Column("source_version", sa.String(32), nullable=True))
    op.execute("UPDATE records SET source_version = 'legacy-unknown' WHERE source_version IS NULL")


def downgrade() -> None:
    op.drop_column("records", "source_version")
