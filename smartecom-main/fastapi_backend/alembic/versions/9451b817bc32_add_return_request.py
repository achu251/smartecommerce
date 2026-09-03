"""add return request

Revision ID: 9451b817bc32
Revises: 19ed5e92cdd4
Create Date: 2026-09-02 22:07:23.156920

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '9451b817bc32'
down_revision: Union[str, Sequence[str], None] = '19ed5e92cdd4'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    pass


def downgrade() -> None:
    """Downgrade schema."""
    pass
