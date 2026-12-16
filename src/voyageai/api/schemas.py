from datetime import date, datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field, field_validator

from voyageai.schemas.travel import (
    AccessibilityRequirement,
    AccommodationBudget,
    AccommodationType,
    BudgetPreference,
    DateFlexibility,
    DietaryPreference,
    TravelCompanion,
    TravelPace,
    TravelPurpose,
    TransportationType,
)
from voyageai.schemas.flights import FlightOption, RoundTripFlightSelection

class TravelDestinationResponse(BaseModel):
    """API response representing a saved destination."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    country: str
    locations: list[str]


class TravelRequestResponse(BaseModel):
    """API response representing a saved travel request."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    start_date: date | None
    end_date: date | None
    trip_duration_days: int
    number_of_adults: int
    number_of_children: int
    number_of_infants: int
    total_budget: Decimal | None
    currency: str | None
    interests: list[str]
    travel_pace: str | None
    budget_preference: str | None
    accommodation_preferences: list[str]
    dietary_preferences: list[str]
    transportation_preferences: list[str]
    accommodation_budget: str | None
    travel_purpose: list[str]
    date_flexibility: str
    departure_location: str | None
    return_location: str | None
    travel_companions: list[str]
    accessibility_requirements: list[str]
    additional_preferences: list[str]
    created_at: datetime
    destinations: list[TravelDestinationResponse]

class TravelRequestUpdate(BaseModel):
    """Schema for updating an existing travel request."""

    model_config = ConfigDict(str_strip_whitespace=True)

    start_date: date | None = None
    end_date: date | None = None

    trip_duration_days: int | None = Field(
        default=None, strict=True, gt=0, le=365
    )
    number_of_adults: int | None = Field(
        default=None, strict=True, ge=1, le=20
    )
    number_of_children: int | None = Field(
        default=None, strict=True, ge=0, le=20
    )
    number_of_infants: int | None = Field(
        default=None, strict=True, ge=0, le=20
    )

    total_budget: Decimal | None = Field(default=None, gt=0)
    currency: str | None = Field(default=None, pattern=r"^[A-Z]{3}$")

    interests: list[str] | None = Field(default=None, max_length=10)

    travel_pace: TravelPace | None = None
    budget_preference: BudgetPreference | None = None

    accommodation_preferences: list[AccommodationType] | None = Field(
        default=None, max_length=5
    )
    dietary_preferences: list[DietaryPreference] | None = Field(
        default=None, max_length=8
    )
    transportation_preferences: list[TransportationType] | None = Field(
        default=None, max_length=9
    )

    accommodation_budget: AccommodationBudget | None = None
    travel_purpose: list[TravelPurpose] | None = Field(
        default=None, max_length=5
    )
    date_flexibility: DateFlexibility | None = None

    departure_location: str | None = Field(default=None, min_length=2, max_length=150)
    return_location: str | None = Field(default=None, min_length=2, max_length=150)

    travel_companions: list[TravelCompanion] | None = Field(
        default=None, max_length=6
    )
    accessibility_requirements: list[AccessibilityRequirement] | None = Field(
        default=None, max_length=6
    )
    additional_preferences: list[str] | None = Field(
        default=None, max_length=20
    )

    @field_validator("currency")
    @classmethod
    def validate_currency(cls, value: str | None) -> str | None:
        if value is not None:
            import pycountry

            if pycountry.currencies.get(alpha_3=value) is None:
                raise ValueError("Currency must be a valid ISO 4217 code.")

        return value


class WorkflowExecutionResponse(BaseModel):
    """API response representing a workflow execution."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    travel_request_id: int
    thread_id: str
    status: str
    error_message: str | None = None
    created_at: datetime
    updated_at: datetime

class WorkflowResumeRequest(BaseModel):
    """Request containing the user's response to a workflow interruption."""

    user_response: str | dict

class FlightSearchRequest(BaseModel):
    """Request containing round-trip flight search details."""

    origin: str = Field(pattern=r"^[A-Za-z]{3}$")
    destination: str = Field(pattern=r"^[A-Za-z]{3}$")
    outbound_date: date
    return_date: date
    currency: str = Field(default="INR", pattern=r"^[A-Za-z]{3}$")
    adults: int = Field(default=1, ge=1, le=20)
    travel_class: int = Field(default=1, ge=1, le=4)


class FlightSearchResponse(BaseModel):
    """Response containing available flight options."""

    flights: list[FlightOption]

class FlightSelectionRequest(BaseModel):
    """Request containing the user's selected round-trip flights."""

    outbound_flight: FlightOption
    return_flight: FlightOption
    
class FlightSelectionResponse(BaseModel):
    """Response containing the combined round-trip flight selection."""

    selection: RoundTripFlightSelection