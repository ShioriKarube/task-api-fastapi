"""add due_date to tasks

Revision ID: bc699132c554
Revises: 9cca5a2a8d18
Create Date: 2026-12-31 22:07:36.620164

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'bc699132c554'
down_revision: Union[str, Sequence[str], None] = '9cca5a2a8d18'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.add_column('tasks', sa.Column('due_date', sa.Date(), nullable=True))


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_column('tasks', 'due_date')
