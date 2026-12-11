"""expand travel request model

Revision ID: e4bf57957871
Revises: 07dbac227e61
Create Date: 2026-12-11 15:30:56.312991
"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "e4bf57957871"
down_revision: Union[str, Sequence[str], None] = "07dbac227e61"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Expand the travel request table without losing existing data."""

    # Travel dates
    op.add_column(
        "travel_requests",
        sa.Column("start_date", sa.Date(), nullable=True),
    )
    op.add_column(
        "travel_requests",
        sa.Column("end_date", sa.Date(), nullable=True),
    )

    # Budget
    op.add_column(
        "travel_requests",
        sa.Column(
            "total_budget",
            sa.Numeric(precision=18, scale=2),
            nullable=True,
        ),
    )
    op.add_column(
        "travel_requests",
        sa.Column("currency", sa.String(length=3), nullable=True),
    )

    # Travel preferences
    op.add_column(
        "travel_requests",
        sa.Column(
            "interests",
            sa.JSON(),
            nullable=False,
            server_default=sa.text("'[]'"),
        ),
    )
    op.add_column(
        "travel_requests",
        sa.Column("travel_pace", sa.String(length=50), nullable=True),
    )
    op.add_column(
        "travel_requests",
        sa.Column("budget_preference", sa.String(length=50), nullable=True),
    )
    op.add_column(
        "travel_requests",
        sa.Column(
            "accommodation_preferences",
            sa.JSON(),
            nullable=False,
            server_default=sa.text("'[]'"),
        ),
    )
    op.add_column(
        "travel_requests",
        sa.Column(
            "dietary_preferences",
            sa.JSON(),
            nullable=False,
            server_default=sa.text("'[]'"),
        ),
    )
    op.add_column(
        "travel_requests",
        sa.Column(
            "transportation_preferences",
            sa.JSON(),
            nullable=False,
            server_default=sa.text("'[]'"),
        ),
    )
    op.add_column(
        "travel_requests",
        sa.Column(
            "accommodation_budget",
            sa.String(length=50),
            nullable=True,
        ),
    )
    op.add_column(
        "travel_requests",
        sa.Column(
            "travel_purpose",
            sa.JSON(),
            nullable=False,
            server_default=sa.text("'[]'"),
        ),
    )
    op.add_column(
        "travel_requests",
        sa.Column(
            "date_flexibility",
            sa.String(length=50),
            nullable=False,
            server_default=sa.text("'fixed'"),
        ),
    )

    # Departure and return locations
    op.add_column(
        "travel_requests",
        sa.Column("departure_location", sa.String(length=150), nullable=True),
    )
    op.add_column(
        "travel_requests",
        sa.Column("return_location", sa.String(length=150), nullable=True),
    )

    # Additional traveler requirements
    op.add_column(
        "travel_requests",
        sa.Column(
            "travel_companions",
            sa.JSON(),
            nullable=False,
            server_default=sa.text("'[]'"),
        ),
    )
    op.add_column(
        "travel_requests",
        sa.Column(
            "accessibility_requirements",
            sa.JSON(),
            nullable=False,
            server_default=sa.text("'[]'"),
        ),
    )
    op.add_column(
        "travel_requests",
        sa.Column(
            "additional_preferences",
            sa.JSON(),
            nullable=False,
            server_default=sa.text("'[]'"),
        ),
    )

    # Intentionally retain the legacy destination column.
    # Existing records may still contain destination information there.


def downgrade() -> None:
    """Remove expanded fields while preserving the legacy destination column."""

    op.drop_column("travel_requests", "additional_preferences")
    op.drop_column("travel_requests", "accessibility_requirements")
    op.drop_column("travel_requests", "travel_companions")
    op.drop_column("travel_requests", "return_location")
    op.drop_column("travel_requests", "departure_location")
    op.drop_column("travel_requests", "date_flexibility")
    op.drop_column("travel_requests", "travel_purpose")
    op.drop_column("travel_requests", "accommodation_budget")
    op.drop_column("travel_requests", "transportation_preferences")
    op.drop_column("travel_requests", "dietary_preferences")
    op.drop_column("travel_requests", "accommodation_preferences")
    op.drop_column("travel_requests", "budget_preference")
    op.drop_column("travel_requests", "travel_pace")
    op.drop_column("travel_requests", "interests")
    op.drop_column("travel_requests", "currency")
    op.drop_column("travel_requests", "total_budget")
    op.drop_column("travel_requests", "end_date")
    op.drop_column("travel_requests", "start_date")
