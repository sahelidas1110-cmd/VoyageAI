import pytest
from pydantic import ValidationError

from voyageai.schemas.travel import TravelRequest


def test_valid_integer_inputs():
    request = TravelRequest(
        trip_duration_days=7,
        number_of_adults=2,
        number_of_children=1,
        number_of_infants=0,
    )

    assert request.trip_duration_days == 7
    assert request.number_of_adults == 2
    assert request.number_of_children == 1
    assert request.number_of_infants == 0


@pytest.mark.parametrize(
    "field",
    [
        "trip_duration_days",
        "number_of_adults",
        "number_of_children",
        "number_of_infants",
    ],
)
def test_float_inputs_are_rejected(field):
    data = {
        "trip_duration_days": 7,
        "number_of_adults": 2,
        "number_of_children": 0,
        "number_of_infants": 0,
    }

    data[field] = 2.0

    with pytest.raises(ValidationError):
        TravelRequest(**data)


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("trip_duration_days", 0),
        ("number_of_adults", 0),
        ("number_of_children", -1),
        ("number_of_infants", -1),
    ],
)
def test_invalid_numeric_ranges_are_rejected(field, value):
    data = {
        "trip_duration_days": 7,
        "number_of_adults": 2,
        "number_of_children": 0,
        "number_of_infants": 0,
    }

    data[field] = value

    with pytest.raises(ValidationError):
        TravelRequest(**data)
