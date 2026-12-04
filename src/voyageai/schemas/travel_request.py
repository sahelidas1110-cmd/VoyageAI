from datetime import date, time
from decimal import Decimal
from enum import Enum
from typing import Annotated

import pycountry
from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    computed_field,
    model_validator,
)


class BudgetType(str, Enum):
    STRICT = "strict"
    FLEXIBLE = "flexible"


class TravelDateMode(str, Enum):
    FIXED = "fixed"
    FLEXIBLE = "flexible"


class TravelPace(str, Enum):
    RELAXED = "relaxed"
    MODERATE = "moderate"
    PACKED = "packed"


class TransportPreference(str, Enum):
    PUBLIC_TRANSPORT = "public_transport"
    PRIVATE_VEHICLE = "private_vehicle"
    TAXI = "taxi"
    MIXED = "mixed"


class AccommodationPreference(str, Enum):
    HOTEL = "hotel"
    HOSTEL = "hostel"
    RESORT = "resort"
    APARTMENT = "apartment"
    GUESTHOUSE = "guesthouse"
    HOMESTAY = "homestay"


class TripPlanningMode(str, Enum):
    DESTINATION_BASED = "destination_based"
    DISCOVERY_BASED = "discovery_based"


class TravelRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    destination: str = Field(min_length=1)
    origin: str = Field(min_length=1)
    trip_planning_mode: TripPlanningMode = TripPlanningMode.DESTINATION_BASED
    travel_interests: list[str] = Field(default_factory=list)
    travel_date_mode: TravelDateMode
    preferred_travel_months: list[Annotated[int, Field(ge=1, le=12)]] = Field(
        default_factory=list,
        max_length=12,
    )
    preferred_travel_year: int | None = Field(
        default=None,
    )
    preferred_travel_start_date: date | None = None
    preferred_travel_end_date: date | None = None
    travel_pace: TravelPace = TravelPace.MODERATE
    preferred_start_time: time | None = None
    transport_preference: TransportPreference = TransportPreference.MIXED
    accessibility_requirements: list[str] = Field(default_factory=list)
    accommodation_preferences: list[AccommodationPreference] = Field(
        default_factory=list
    )
    dietary_preferences: list[str] = Field(default_factory=list)
    food_allergies: list[str] = Field(default_factory=list)
    custom_preferences: list[str] = Field(default_factory=list)
    departure_date: date | None = None
    return_date: date | None = None
    trip_duration_days: int = Field(gt=0)
    number_of_adults: int = Field(ge=1)
    number_of_children: int = Field(default=0, ge=0)
    number_of_infants: int = Field(default=0, ge=0)
    budget_amount: Decimal | None = Field(default=None, gt=0)
    budget_currency: str | None = Field(
        default=None,
        min_length=3,
        max_length=3,
        pattern=r"^[A-Z]{3}$",
    )
    include_international_flights: bool = False
    budget_type: BudgetType | None = None
    budget_flexibility_percentage: Decimal | None = Field(
        default=None,
        ge=0,
        le=100,
    )

    @computed_field
    @property
    def total_travellers(self) -> int:
        return self.number_of_adults + self.number_of_children + self.number_of_infants

    @computed_field
    @property
    def maximum_budget(self) -> Decimal | None:
        if self.budget_amount is None:
            return None

        if self.budget_type == BudgetType.FLEXIBLE:
            flexibility = self.budget_flexibility_percentage or Decimal(0)
            return self.budget_amount * (Decimal(1) + flexibility / Decimal(100))

        return self.budget_amount

    @model_validator(mode="after")
    def validate_travel_request(self):
        if self.budget_amount is None:
            if self.budget_currency is not None:
                raise ValueError(
                    "Budget currency cannot be provided without a budget amount."
                )

            if self.budget_type is not None:
                raise ValueError(
                    "Budget type cannot be provided without a budget amount."
                )

            if self.budget_flexibility_percentage is not None:
                raise ValueError(
                    "Budget flexibility percentage cannot be "
                    "provided without a budget amount."
                )

        else:
            if self.budget_currency is None:
                raise ValueError(
                    "Budget currency is required when a budget amount is provided."
                )

            if self.budget_type is None:
                raise ValueError(
                    "Budget type is required when a budget amount is provided."
                )

            if (
                self.budget_type == BudgetType.FLEXIBLE
                and self.budget_flexibility_percentage is None
            ):
                raise ValueError(
                    "A flexibility percentage is required for a flexible budget."
                )

            if (
                self.budget_type == BudgetType.STRICT
                and self.budget_flexibility_percentage is not None
            ):
                raise ValueError(
                    "A flexibility percentage is not allowed for a strict budget."
                )

        if (
            self.budget_currency is not None
            and pycountry.currencies.get(alpha_3=self.budget_currency) is None
        ):
            raise ValueError(
                f"'{self.budget_currency}' is not a valid ISO 4217 currency code."
            )

        if self.travel_date_mode == TravelDateMode.FIXED:
            if self.departure_date is None:
                raise ValueError("Departure date is required for fixed-date trips.")

            if self.return_date is None:
                raise ValueError("Return date is required for fixed-date trips.")

        if (
            self.departure_date is not None
            and self.return_date is not None
            and self.return_date <= self.departure_date
        ):
            raise ValueError("Return date must be later than departure date.")

        if self.departure_date is not None and self.return_date is not None:
            actual_duration = (self.return_date - self.departure_date).days

            if actual_duration != self.trip_duration_days:
                raise ValueError(
                    "Trip duration must match the difference "
                    "between departure and return dates."
                )

        if (
            self.preferred_travel_start_date is not None
            and self.preferred_travel_end_date is not None
            and self.preferred_travel_end_date < self.preferred_travel_start_date
        ):
            raise ValueError(
                "Preferred travel end date cannot be earlier than "
                "preferred travel start date."
            )

        if len(self.preferred_travel_months) != len(set(self.preferred_travel_months)):
            raise ValueError("Preferred travel months must not contain duplicates.")

        today = date.today()

        if self.departure_date is not None and self.departure_date < today:
            raise ValueError("Departure date cannot be in the past.")

        if self.return_date is not None and self.return_date < today:
            raise ValueError("Return date cannot be in the past.")

        if (
            self.preferred_travel_start_date is not None
            and self.preferred_travel_start_date < today
        ):
            raise ValueError("Preferred travel start date cannot be in the past.")

        if (
            self.preferred_travel_end_date is not None
            and self.preferred_travel_end_date < today
        ):
            raise ValueError("Preferred travel end date cannot be in the past.")

        if self.preferred_travel_year is not None:
            if (
                self.preferred_travel_start_date is not None
                and self.preferred_travel_start_date.year != self.preferred_travel_year
            ):
                raise ValueError(
                    "Preferred travel start date must match the preferred travel year."
                )

            if (
                self.preferred_travel_end_date is not None
                and self.preferred_travel_end_date.year != self.preferred_travel_year
            ):
                raise ValueError(
                    "Preferred travel end date must match the preferred travel year."
                )
        if (
            self.preferred_travel_year is not None
            and self.departure_date is not None
            and self.departure_date.year != self.preferred_travel_year
        ):
            raise ValueError("Departure date must match the preferred travel year.")

        if (
            self.preferred_travel_year is not None
            and self.preferred_travel_year < date.today().year
        ):
            raise ValueError("Preferred travel year cannot be in the past.")

        if self.departure_date is not None:
            if (
                self.preferred_travel_start_date is not None
                and self.departure_date < self.preferred_travel_start_date
            ):
                raise ValueError(
                    "Departure date cannot be earlier than "
                    "the preferred travel start date."
                )

            if (
                self.preferred_travel_end_date is not None
                and self.departure_date > self.preferred_travel_end_date
            ):
                raise ValueError(
                    "Departure date cannot be later than the preferred travel end date."
                )
        return self
