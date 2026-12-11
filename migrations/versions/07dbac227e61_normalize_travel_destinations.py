"""normalize travel destinations

Revision ID: 07dbac227e61
Revises: cbcddaa28119
Create Date: 2026-12-11 13:40:08.435648

"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision: str = "07dbac227e61"
down_revision: Union[str, Sequence[str], None] = "cbcddaa28119"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Create the normalized travel destinations table."""

    op.create_table(
        "travel_destinations",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("travel_request_id", sa.Integer(), nullable=False),
        sa.Column("country", sa.String(length=100), nullable=False),
        sa.Column("locations", sa.JSON(), nullable=False),
        sa.ForeignKeyConstraint(
            ["travel_request_id"],
            ["travel_requests.id"],
        ),
        sa.PrimaryKeyConstraint("id"),
    )

    op.create_index(
        op.f("ix_travel_destinations_id"),
        "travel_destinations",
        ["id"],
        unique=False,
    )

    with op.batch_alter_table("travel_requests") as batch_op:
        batch_op.alter_column(
            "destination",
            existing_type=sa.String(length=255),
            nullable=True,
        )


def downgrade() -> None:
    """Safely revert the destination normalization migration."""

    connection = op.get_bind()

    null_count = connection.execute(
        sa.text("SELECT COUNT(*) FROM travel_requests WHERE destination IS NULL")
    ).scalar_one()

    if null_count > 0:
        raise RuntimeError(
            "Cannot downgrade: travel requests contain NULL legacy "
            "destinations. Restore their destination values first."
        )

    op.drop_index(
        op.f("ix_travel_destinations_id"),
        table_name="travel_destinations",
    )

    op.drop_table("travel_destinations")

    with op.batch_alter_table("travel_requests") as batch_op:
        batch_op.alter_column(
            "destination",
            existing_type=sa.String(length=255),
            nullable=False,
        )
