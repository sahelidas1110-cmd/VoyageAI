from voyageai.schemas.travel_preferences import TravelPreferences
from voyageai.schemas.travel_request import (
    AccommodationPreference,
    TransportPreference,
    TravelPace,
)


def test_travel_preferences_uses_default_values():
    preferences = TravelPreferences()

    assert preferences.travel_pace == TravelPace.MODERATE
    assert preferences.transport_preference == TransportPreference.MIXED
    assert preferences.travel_interests == []
    assert preferences.accommodation_preferences == []
    assert preferences.dietary_preferences == []
    assert preferences.food_allergies == []
    assert preferences.accessibility_requirements == []
    assert preferences.custom_preferences == []


def test_travel_preferences_accepts_custom_values():
    preferences = TravelPreferences(
        travel_pace=TravelPace.RELAXED,
        transport_preference=TransportPreference.PUBLIC_TRANSPORT,
        travel_interests=["History", "Nature", "Food"],
        dietary_preferences=["Vegetarian"],
        food_allergies=["Peanuts"],
        accessibility_requirements=["Step-free access"],
        custom_preferences=["Avoid crowded places"],
    )

    assert preferences.travel_pace == TravelPace.RELAXED
    assert preferences.transport_preference == TransportPreference.PUBLIC_TRANSPORT
    assert preferences.travel_interests == ["History", "Nature", "Food"]
    assert preferences.dietary_preferences == ["Vegetarian"]
    assert preferences.food_allergies == ["Peanuts"]
    assert preferences.accessibility_requirements == ["Step-free access"]
    assert preferences.custom_preferences == ["Avoid crowded places"]


def test_travel_preferences_accepts_multiple_accommodation_types():
    preferences = TravelPreferences(
        accommodation_preferences=[
            AccommodationPreference.HOTEL,
            AccommodationPreference.RESORT,
            AccommodationPreference.APARTMENT,
        ]
    )

    assert preferences.accommodation_preferences == [
        AccommodationPreference.HOTEL,
        AccommodationPreference.RESORT,
        AccommodationPreference.APARTMENT,
    ]
