"""allow null hcp email

Revision ID: 7c9b9f5a2d1c
Revises: 2a76d073f9f2
Create Date: 2026-07-09 13:15:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "7c9b9f5a2d1c"
down_revision: Union[str, Sequence[str], None] = "2a76d073f9f2"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.alter_column(
        "hcps",
        "email",
        existing_type=sa.String(length=255),
        nullable=True,
    )


def downgrade() -> None:
    op.alter_column(
        "hcps",
        "email",
        existing_type=sa.String(length=255),
        nullable=False,
    )