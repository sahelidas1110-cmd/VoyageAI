from pydantic import BaseModel, ConfigDict, Field

from voyageai.schemas.travel_request import (
    AccommodationPreference,
    TransportPreference,
    TravelPace,
)


class TravelPreferences(BaseModel):
    """Stores traveller preferences for personalized trip planning."""

    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True,
    )
    travel_pace: TravelPace = TravelPace.MODERATE
    travel_interests: list[str] = Field(default_factory=list)
    accommodation_preferences: list[AccommodationPreference] = Field(
        default_factory=list
    )
    transport_preference: TransportPreference = TransportPreference.MIXED
    dietary_preferences: list[str] = Field(default_factory=list)
    food_allergies: list[str] = Field(default_factory=list)
    accessibility_requirements: list[str] = Field(default_factory=list)
    custom_preferences: list[str] = Field(default_factory=list)
