import pytest
from pydantic import ValidationError

from voyageai.schemas.travel import DestinationRequest, TravelRequest


def test_destination_accepts_multiple_cities():
    destination = DestinationRequest(
        country="Japan",
        locations=["Tokyo", "Kyoto", "Osaka"],
    )

    assert destination.country == "Japan"
    assert destination.locations == ["Tokyo", "Kyoto", "Osaka"]


def test_destination_allows_empty_locations():
    destination = DestinationRequest(country="Japan")

    assert destination.locations == []


def test_destination_strips_whitespace():
    destination = DestinationRequest(
        country=" Japan ",
        locations=[" Tokyo ", " Kyoto "],
    )

    assert destination.country == "Japan"
    assert destination.locations == ["Tokyo", "Kyoto"]


def test_destination_rejects_duplicate_locations():
    with pytest.raises(ValidationError, match="Duplicate locations"):
        DestinationRequest(
            country="Japan",
            locations=["Tokyo", "TOKYO"],
        )


def test_destination_rejects_invalid_country():
    with pytest.raises(ValidationError):
        DestinationRequest(country="!!!")


def test_travel_request_accepts_multiple_countries():
    request = TravelRequest(
        destinations=[
            {"country": "Japan", "locations": ["Tokyo", "Kyoto"]},
            {"country": "South Korea", "locations": ["Seoul", "Busan"]},
        ],
        trip_duration_days=10,
        number_of_adults=2,
    )

    assert len(request.destinations) == 2
    assert request.destinations[0].country == "Japan"
    assert request.destinations[1].country == "South Korea"


def test_travel_request_allows_empty_destinations():
    request = TravelRequest(
        trip_duration_days=7,
        number_of_adults=2,
    )

    assert request.destinations == []


def test_travel_request_rejects_duplicate_countries():
    with pytest.raises(ValidationError, match="Duplicate countries"):
        TravelRequest(
            destinations=[
                {"country": "Japan"},
                {"country": "JAPAN"},
            ],
            trip_duration_days=7,
            number_of_adults=2,
        )
