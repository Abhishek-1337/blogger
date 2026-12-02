"""create regenerated_contents

Revision ID: 0005
Revises: 0004
Create Date: 2026-12-01

"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0005"
down_revision: str | None = "0004"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "regenerated_contents",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("search_entry_id", sa.Integer(), nullable=False),
        sa.Column("research_brief", sa.Text(), nullable=False, server_default=""),
        sa.Column("outline", sa.JSON(), nullable=False, server_default="[]"),
        sa.Column("sections", sa.JSON(), nullable=False, server_default="[]"),
        sa.Column(
            "outline_approved", sa.Boolean(), nullable=False, server_default="false"
        ),
        sa.Column(
            "outline_revisions", sa.Integer(), nullable=False, server_default="0"
        ),
        sa.Column("outline_feedback", sa.Text(), nullable=False, server_default=""),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
        sa.ForeignKeyConstraint(["search_entry_id"], ["search_entries.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        "ix_regenerated_contents_search_entry_id",
        "regenerated_contents",
        ["search_entry_id"],
    )


def downgrade() -> None:
    op.drop_index(
        "ix_regenerated_contents_search_entry_id", table_name="regenerated_contents"
    )
    op.drop_table("regenerated_contents")
