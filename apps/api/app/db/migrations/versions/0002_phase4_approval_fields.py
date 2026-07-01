"""Add Phase 4 approval risk fields.

Revision ID: 0002_phase4_approval_fields
Revises: 0001_initial
Create Date: 2026-07-02
"""

import sqlalchemy as sa
from alembic import op

revision = "0002_phase4_approval_fields"
down_revision = "0001_initial"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "approval_requests",
        sa.Column("risk_level", sa.String(length=50), nullable=False, server_default="high"),
    )
    op.add_column(
        "approval_requests",
        sa.Column("risk_reasons_json", sa.JSON(), nullable=False, server_default="[]"),
    )


def downgrade() -> None:
    op.drop_column("approval_requests", "risk_reasons_json")
    op.drop_column("approval_requests", "risk_level")
