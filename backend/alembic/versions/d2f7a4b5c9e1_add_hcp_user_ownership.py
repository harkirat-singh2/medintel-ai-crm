"""add hcp user ownership

Revision ID: d2f7a4b5c9e1
Revises: 7c9b9f5a2d1c
Create Date: 2026-07-09 14:30:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "d2f7a4b5c9e1"
down_revision: Union[str, Sequence[str], None] = "7c9b9f5a2d1c"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "hcps",
        sa.Column("user_id", sa.Uuid(), nullable=True),
    )
    op.create_index(op.f("ix_hcps_user_id"), "hcps", ["user_id"], unique=False)
    op.create_foreign_key(
        "fk_hcps_user_id_users",
        "hcps",
        "users",
        ["user_id"],
        ["id"],
        ondelete="CASCADE",
    )

    connection = op.get_bind()

    # Prefer the owning user from interactions when the HCP has been used already.
    connection.execute(
        sa.text(
            """
            UPDATE hcps
            SET user_id = ownership.user_id
            FROM (
                SELECT hcp_id, MIN(user_id::text)::uuid AS user_id
                FROM interactions
                GROUP BY hcp_id
                HAVING COUNT(DISTINCT user_id) = 1
            ) AS ownership
            WHERE hcps.id = ownership.hcp_id
              AND hcps.user_id IS NULL
            """
        )
    )

    # Fall back to the earliest user so legacy rows can be upgraded safely.
    default_user_row = connection.execute(
        sa.text("SELECT id FROM users ORDER BY created_at ASC LIMIT 1")
    ).first()
    if default_user_row:
        connection.execute(
            sa.text("UPDATE hcps SET user_id = :user_id WHERE user_id IS NULL"),
            {"user_id": default_user_row[0]},
        )

    op.alter_column("hcps", "user_id", nullable=False)
    op.drop_constraint("hcps_email_key", "hcps", type_="unique")
    op.create_unique_constraint("uq_hcps_user_email", "hcps", ["user_id", "email"])


def downgrade() -> None:
    op.drop_constraint("uq_hcps_user_email", "hcps", type_="unique")
    op.create_unique_constraint("hcps_email_key", "hcps", ["email"])
    op.drop_constraint("fk_hcps_user_id_users", "hcps", type_="foreignkey")
    op.drop_index(op.f("ix_hcps_user_id"), table_name="hcps")
    op.drop_column("hcps", "user_id")
