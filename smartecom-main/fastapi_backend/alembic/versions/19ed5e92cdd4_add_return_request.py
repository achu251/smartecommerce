"""add return request

Revision ID: 19ed5e92cdd4
Revises: de481b3cc2a4
Create Date: 2026-08-31 12:10:01.956296

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "19ed5e92cdd4"
down_revision: Union[str, Sequence[str], None] = "de481b3cc2a4"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.create_table(
        "return_requests",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("order_id", sa.Integer(), nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("reason", sa.String(length=255), nullable=False),
        sa.Column("comment", sa.Text(), nullable=True),
        sa.Column("status", sa.String(length=30), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(["order_id"], ["orders.id"]),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"]),
        sa.PrimaryKeyConstraint("id"),
    )

    op.create_index(
        "ix_return_requests_id",
        "return_requests",
        ["id"],
        unique=False,
    )

    op.create_index(
        "ix_return_requests_order_id",
        "return_requests",
        ["order_id"],
        unique=False,
    )

    op.create_index(
        "ix_return_requests_user_id",
        "return_requests",
        ["user_id"],
        unique=False,
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_index(
        "ix_return_requests_user_id",
        table_name="return_requests",
    )

    op.drop_index(
        "ix_return_requests_order_id",
        table_name="return_requests",
    )

    op.drop_index(
        "ix_return_requests_id",
        table_name="return_requests",
    )

    op.drop_table("return_requests")