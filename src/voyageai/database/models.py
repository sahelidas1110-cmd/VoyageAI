from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import (
    JSON,
    Date,
    DateTime,
    ForeignKey,
    Integer,
    Numeric,
    String,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from voyageai.database.connection import Base

from sqlalchemy import Text


class TravelRequestModel(Base):
    """Database model representing a travel planning request."""

    __tablename__ = "travel_requests"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        index=True,
    )

    # Travel dates and duration
    start_date: Mapped[date | None] = mapped_column(
        Date,
        nullable=True,
    )

    end_date: Mapped[date | None] = mapped_column(
        Date,
        nullable=True,
    )

    trip_duration_days: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    # Traveler details
    number_of_adults: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    number_of_children: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=False,
    )

    number_of_infants: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=False,
    )

    # Budget
    total_budget: Mapped[Decimal | None] = mapped_column(
        Numeric(18, 2),
        nullable=True,
    )

    currency: Mapped[str | None] = mapped_column(
        String(3),
        nullable=True,
    )

    # Travel preferences
    interests: Mapped[list[str]] = mapped_column(
        JSON,
        default=list,
        nullable=False,
    )

    travel_pace: Mapped[str | None] = mapped_column(
        String(50),
        nullable=True,
    )

    budget_preference: Mapped[str | None] = mapped_column(
        String(50),
        nullable=True,
    )

    accommodation_preferences: Mapped[list[str]] = mapped_column(
        JSON,
        default=list,
        nullable=False,
    )

    dietary_preferences: Mapped[list[str]] = mapped_column(
        JSON,
        default=list,
        nullable=False,
    )

    transportation_preferences: Mapped[list[str]] = mapped_column(
        JSON,
        default=list,
        nullable=False,
    )

    accommodation_budget: Mapped[str | None] = mapped_column(
        String(50),
        nullable=True,
    )

    travel_purpose: Mapped[list[str]] = mapped_column(
        JSON,
        default=list,
        nullable=False,
    )

    date_flexibility: Mapped[str] = mapped_column(
        String(50),
        default="fixed",
        nullable=False,
    )

    # Departure and return locations
    departure_location: Mapped[str | None] = mapped_column(
        String(150),
        nullable=True,
    )

    return_location: Mapped[str | None] = mapped_column(
        String(150),
        nullable=True,
    )

    # Additional traveler requirements
    travel_companions: Mapped[list[str]] = mapped_column(
        JSON,
        default=list,
        nullable=False,
    )

    accessibility_requirements: Mapped[list[str]] = mapped_column(
        JSON,
        default=list,
        nullable=False,
    )

    additional_preferences: Mapped[list[str]] = mapped_column(
        JSON,
        default=list,
        nullable=False,
    )

    # Record creation timestamp
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    # Relationship with destinations
    destinations: Mapped[list["TravelDestinationModel"]] = relationship(
        back_populates="travel_request",
        cascade="all, delete-orphan",
    )


class TravelDestinationModel(Base):
    """Database model representing a destination within a travel request."""

    __tablename__ = "travel_destinations"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        index=True,
    )

    travel_request_id: Mapped[int] = mapped_column(
        ForeignKey("travel_requests.id"),
        nullable=False,
    )

    country: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    locations: Mapped[list[str]] = mapped_column(
        JSON,
        default=list,
        nullable=False,
    )

    travel_request: Mapped["TravelRequestModel"] = relationship(
        back_populates="destinations",
    )


class WorkflowExecutionModel(Base):
    """Database model representing a workflow execution."""

    __tablename__ = "workflow_executions"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        index=True,
    )

    travel_request_id: Mapped[int] = mapped_column(
        ForeignKey("travel_requests.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    thread_id: Mapped[str] = mapped_column(
        String(100),
        unique=True,
        nullable=False,
        index=True,
    )

    status: Mapped[str] = mapped_column(
        String(30),
        default="pending",
        nullable=False,
    )

    error_message: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )