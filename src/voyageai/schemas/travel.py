from datetime import date
from decimal import Decimal
from enum import StrEnum

import pycountry
from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    field_validator,
    model_validator,
)


class TravelPace(StrEnum):
    RELAXED = "relaxed"
    MODERATE = "moderate"
    FAST = "fast"


class BudgetPreference(StrEnum):
    LOW = "low"
    MODERATE = "moderate"
    LUXURY = "luxury"


class AccommodationType(StrEnum):
    HOTEL = "hotel"
    HOSTEL = "hostel"
    RESORT = "resort"
    APARTMENT = "apartment"
    GUESTHOUSE = "guesthouse"
    HOMESTAY = "homestay"
    VILLA = "villa"


class DietaryPreference(StrEnum):
    VEGETARIAN = "vegetarian"
    VEGAN = "vegan"
    JAIN = "jain"
    HALAL = "halal"
    KOSHER = "kosher"
    GLUTEN_FREE = "gluten_free"
    DAIRY_FREE = "dairy_free"
    NO_PREFERENCE = "no_preference"


class TransportationType(StrEnum):
    FLIGHT = "flight"
    TRAIN = "train"
    BUS = "bus"
    CAR_RENTAL = "car_rental"
    PRIVATE_TRANSFER = "private_transfer"
    PUBLIC_TRANSPORT = "public_transport"
    TAXI = "taxi"
    WALKING = "walking"
    CYCLING = "cycling"


class AccommodationBudget(StrEnum):
    BUDGET = "budget"
    MID_RANGE = "mid_range"
    PREMIUM = "premium"
    LUXURY = "luxury"


class TravelPurpose(StrEnum):
    LEISURE = "leisure"
    BUSINESS = "business"
    HONEYMOON = "honeymoon"
    FAMILY_VACATION = "family_vacation"
    ADVENTURE = "adventure"
    CULTURAL_EXPLORATION = "cultural_exploration"
    RELIGIOUS = "religious"
    WELLNESS = "wellness"
    SOLO_TRAVEL = "solo_travel"


class DateFlexibility(StrEnum):
    FIXED = "fixed"
    FLEXIBLE_WITHIN_3_DAYS = "flexible_within_3_days"
    FLEXIBLE_WITHIN_7_DAYS = "flexible_within_7_days"
    VERY_FLEXIBLE = "very_flexible"


class TravelCompanion(StrEnum):
    SOLO = "solo"
    PARTNER = "partner"
    FAMILY = "family"
    FRIENDS = "friends"
    COLLEAGUES = "colleagues"
    GROUP = "group"


class AccessibilityRequirement(StrEnum):
    WHEELCHAIR_ACCESS = "wheelchair_access"
    MOBILITY_ASSISTANCE = "mobility_assistance"
    STEP_FREE_ACCESS = "step_free_access"
    ACCESSIBLE_BATHROOM = "accessible_bathroom"
    VISUAL_ASSISTANCE = "visual_assistance"
    HEARING_ASSISTANCE = "hearing_assistance"


class DestinationRequest(BaseModel):
    """Represent a country and the locations to visit within it."""

    model_config = ConfigDict(str_strip_whitespace=True)

    country: str = Field(
        min_length=2,
        max_length=100,
        description="Country the traveler wants to visit.",
    )

    locations: list[str] = Field(
        default_factory=list,
        max_length=20,
        description="Cities or locations to visit within the country.",
    )

    @field_validator("country")
    @classmethod
    def validate_country(cls, value: str) -> str:
        """Reject country names containing only whitespace or punctuation."""
        if not any(character.isalnum() for character in value):
            raise ValueError("Country must contain letters or numbers.")
        return value

    @field_validator("locations")
    @classmethod
    def validate_locations(cls, value: list[str]) -> list[str]:
        """Reject empty or invalid city names."""
        for location in value:
            if not any(character.isalnum() for character in location):
                raise ValueError("Each location must contain letters or numbers.")
        return value

    @field_validator("locations")
    @classmethod
    def validate_unique_locations(cls, value: list[str]) -> list[str]:
        """Ensure each city appears only once within a country."""
        normalized_locations = [location.casefold() for location in value]

        if len(normalized_locations) != len(set(normalized_locations)):
            raise ValueError("Duplicate locations are not allowed.")

        return value


class TravelRequest(BaseModel):
    """Validated travel requirements submitted by a traveler."""

    model_config = ConfigDict(str_strip_whitespace=True)

    start_date: date | None = Field(
        default=None,
        description="Preferred travel start date.",
    )

    end_date: date | None = Field(
        default=None,
        description="Preferred travel end date.",
    )

    trip_duration_days: int = Field(
        strict=True,
        gt=0,
        le=365,
        description="Total duration of the trip in days.",
    )

    number_of_adults: int = Field(
        strict=True,
        ge=1,
        le=20,
        description="Number of adult travelers.",
    )

    number_of_children: int = Field(
        strict=True,
        default=0,
        ge=0,
        le=20,
        description="Number of children traveling.",
    )

    number_of_infants: int = Field(
        strict=True,
        default=0,
        ge=0,
        le=20,
        description="Number of infants traveling.",
    )

    interests: list[str] = Field(
        default_factory=list,
        max_length=10,
        description="Travel interests and preferred experiences.",
    )

    travel_pace: TravelPace | None = Field(
        default=None,
        description="Preferred travel pace.",
    )

    budget_preference: BudgetPreference | None = Field(
        default=None,
        description="Preferred travel spending category.",
    )

    total_budget: Decimal | None = Field(
        default=None,
        gt=0,
        description="Maximum total trip budget.",
    )

    currency: str | None = Field(
        default=None,
        pattern=r"^[A-Z]{3}$",
        description="ISO 4217 currency code for the travel budget.",
    )

    accommodation_preferences: list[AccommodationType] = Field(
        default_factory=list,
        max_length=5,
        description="Preferred types of accommodation.",
    )

    dietary_preferences: list[DietaryPreference] = Field(
        default_factory=list,
        max_length=8,
        description="Dietary requirements and preferences of the travelers.",
    )

    transportation_preferences: list[TransportationType] = Field(
        default_factory=list,
        max_length=9,
        description="Preferred modes of transportation during the trip.",
    )

    accommodation_budget: AccommodationBudget | None = Field(
        default=None,
        description="Preferred accommodation price category.",
    )

    travel_purpose: list[TravelPurpose] = Field(
        default_factory=list,
        max_length=5,
        description="Primary purposes of the trip.",
    )

    date_flexibility: DateFlexibility = Field(
        default=DateFlexibility.FIXED,
        description="How flexible the traveler is with travel dates.",
    )

    departure_location: str | None = Field(
        default=None,
        min_length=2,
        max_length=150,
        description="City or location from which the traveler will depart.",
    )

    return_location: str | None = Field(
        default=None,
        min_length=2,
        max_length=150,
        description="City or location where the traveler wants to end the journey.",
    )

    travel_companions: list[TravelCompanion] = Field(
        default_factory=list,
        max_length=6,
        description="Preferred travel companion categories.",
    )

    accessibility_requirements: list[AccessibilityRequirement] = Field(
        default_factory=list,
        max_length=6,
        description="Accessibility requirements for travelers.",
    )

    additional_preferences: list[str] = Field(
        default_factory=list,
        max_length=20,
        description="Additional travel preferences or special requests.",
    )

    destinations: list[DestinationRequest] = Field(
        default_factory=list,
        max_length=10,
        description="Countries and their cities included in the travel plan.",
    )

    @model_validator(mode="after")
    def validate_travel_dates(self):
        """Validate travel date order and trip duration."""

        if self.start_date is not None and self.end_date is not None:
            if self.end_date < self.start_date:
                raise ValueError("End date cannot be before start date.")

            calculated_duration = (self.end_date - self.start_date).days + 1

            if calculated_duration != self.trip_duration_days:
                raise ValueError(
                    "Trip duration must match the inclusive travel date range."
                )

        return self

    @field_validator("currency")
    @classmethod
    def validate_currency(cls, value: str | None) -> str | None:
        if value is not None and pycountry.currencies.get(alpha_3=value) is None:
            raise ValueError("Currency must be a valid ISO 4217 currency code.")
        return value

    @field_validator("destinations")
    @classmethod
    def validate_unique_countries(
        cls,
        value: list[DestinationRequest],
    ) -> list[DestinationRequest]:
        """Ensure each country appears only once."""
        countries = [destination.country.casefold() for destination in value]

        if len(countries) != len(set(countries)):
            raise ValueError("Duplicate countries are not allowed.")

        return value

    @field_validator("interests", "additional_preferences")
    @classmethod
    def validate_text_preferences(
        cls,
        value: list[str],
    ) -> list[str]:
        """Reject empty and duplicate text preferences."""

        normalized_values = [item.strip() for item in value]

        if any(not item for item in normalized_values):
            raise ValueError("Preferences cannot contain empty values.")

        comparison_values = [item.casefold() for item in normalized_values]

        if len(comparison_values) != len(set(comparison_values)):
            raise ValueError("Duplicate preferences are not allowed.")

        return normalized_values

    @field_validator("departure_location", "return_location")
    @classmethod
    def validate_travel_locations(
        cls,
        value: str | None,
    ) -> str | None:
        """Reject location names without letters or numbers."""

        if value is not None and not any(character.isalnum() for character in value):
            raise ValueError("Location must contain letters or numbers.")

        return value
