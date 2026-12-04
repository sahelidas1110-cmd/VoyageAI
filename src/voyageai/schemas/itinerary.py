from datetime import date, time
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field, model_validator


class Itinerary(BaseModel):
    """Represents a complete travel itinerary."""

    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True,
    )
    destination: str = Field(min_length=1)
    start_date: date
    end_date: date
    summary: str = Field(min_length=1)
    days: list["ItineraryDay"] = Field(default_factory=list)
    currency: str = Field(
        min_length=3,
        max_length=3,
        pattern=r"^[A-Z]{3}$",
    )
    estimated_total_cost: Decimal | None = Field(default=None, ge=0)

    @model_validator(mode="after")
    def validate_date_range(self):
        if self.end_date <= self.start_date:
            raise ValueError("End date must be later than start date.")

        return self

    @model_validator(mode="after")
    def validate_day_sequence(self):
        for index, day in enumerate(self.days, start=1):
            if day.day_number != index:
                raise ValueError(
                    "Itinerary days must be numbered consecutively, starting from 1."
                )

        return self


class ItineraryDay(BaseModel):
    """Represents one day of a travel itinerary."""

    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True,
    )
    day_number: int = Field(gt=0)
    date: date
    title: str = Field(min_length=1)
    description: str = Field(min_length=1)
    activities: list["Activity"] = Field(default_factory=list)


class Activity(BaseModel):
    """Represents an individual activity in a travel itinerary."""

    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True,
    )
    name: str = Field(min_length=1)
    description: str = Field(min_length=1)
    start_time: time
    end_time: time
    location: str = Field(min_length=1)
    estimated_cost: Decimal | None = Field(default=None, ge=0)

    @model_validator(mode="after")
    def validate_activity_time(self):
        if self.end_time <= self.start_time:
            raise ValueError("Activity end time must be later than start time.")

        return self


ItineraryDay.model_rebuild()
Itinerary.model_rebuild()
