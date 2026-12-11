from datetime import date

import pytest
from pydantic import ValidationError

from voyageai.schemas.travel import TravelRequest


def test_valid_travel_date_range():
    request = TravelRequest(
        start_date=date(2027, 3, 10),
        end_date=date(2027, 3, 16),
        trip_duration_days=7,
        number_of_adults=2,
    )

    assert request.trip_duration_days == 7


def test_start_date_without_end_date_is_allowed():
    request = TravelRequest(
        start_date=date(2027, 3, 10),
        trip_duration_days=7,
        number_of_adults=2,
    )

    assert request.start_date == date(2027, 3, 10)
    assert request.end_date is None


def test_end_date_without_start_date_is_allowed():
    request = TravelRequest(
        end_date=date(2027, 3, 16),
        trip_duration_days=7,
        number_of_adults=2,
    )

    assert request.start_date is None
    assert request.end_date == date(2027, 3, 16)


def test_reversed_travel_dates_are_rejected():
    with pytest.raises(ValidationError, match="End date cannot be before"):
        TravelRequest(
            start_date=date(2027, 3, 16),
            end_date=date(2027, 3, 10),
            trip_duration_days=7,
            number_of_adults=2,
        )


def test_inconsistent_trip_duration_is_rejected():
    with pytest.raises(ValidationError, match="Trip duration must match"):
        TravelRequest(
            start_date=date(2027, 3, 10),
            end_date=date(2027, 3, 16),
            trip_duration_days=5,
            number_of_adults=2,
        )
