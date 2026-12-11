import pytest
from pydantic import ValidationError

from voyageai.schemas.travel import TravelRequest


def test_valid_departure_and_return_locations():
    request = TravelRequest(
        departure_location="Kolkata",
        return_location="Delhi",
        trip_duration_days=7,
        number_of_adults=2,
    )

    assert request.departure_location == "Kolkata"
    assert request.return_location == "Delhi"


def test_departure_and_return_locations_are_optional():
    request = TravelRequest(
        trip_duration_days=7,
        number_of_adults=2,
    )

    assert request.departure_location is None
    assert request.return_location is None


@pytest.mark.parametrize(
    "field",
    ["departure_location", "return_location"],
)
def test_punctuation_only_locations_are_rejected(field):
    data = {
        "trip_duration_days": 7,
        "number_of_adults": 2,
        field: "!!!",
    }

    with pytest.raises(
        ValidationError,
        match="Location must contain letters or numbers",
    ):
        TravelRequest(**data)


def test_whitespace_is_stripped_from_locations():
    request = TravelRequest(
        departure_location=" Kolkata ",
        return_location=" Delhi ",
        trip_duration_days=7,
        number_of_adults=2,
    )

    assert request.departure_location == "Kolkata"
    assert request.return_location == "Delhi"
