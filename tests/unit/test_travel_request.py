from datetime import date
from decimal import Decimal

import pytest
from pydantic import ValidationError

from voyageai.schemas.travel_request import (
    BudgetType,
    TransportPreference,
    TravelDateMode,
    TravelPace,
    TravelRequest,
    TripPlanningMode,
)


def test_travel_request_calculates_total_travellers():
    request = TravelRequest(
        destination="Japan",
        origin="Kolkata, India",
        travel_date_mode=TravelDateMode.FLEXIBLE,
        trip_duration_days=7,
        number_of_adults=2,
        number_of_children=1,
        number_of_infants=1,
    )

    assert request.total_travellers == 4


def test_travel_request_uses_moderate_pace_by_default():

    request = TravelRequest(
        destination="Japan",
        origin="Kolkata, India",
        travel_date_mode=TravelDateMode.FLEXIBLE,
        trip_duration_days=7,
        number_of_adults=2,
    )

    assert request.travel_pace == TravelPace.MODERATE


def test_travel_request_calculates_maximum_flexible_budget():

    request = TravelRequest(
        destination="Japan",
        origin="Kolkata, India",
        travel_date_mode=TravelDateMode.FLEXIBLE,
        trip_duration_days=7,
        number_of_adults=2,
        budget_amount=Decimal(200000),
        budget_currency="INR",
        budget_type=BudgetType.FLEXIBLE,
        budget_flexibility_percentage=Decimal(10),
    )

    assert request.maximum_budget == Decimal(220000)


def test_travel_request_calculates_strict_budget():

    request = TravelRequest(
        destination="Japan",
        origin="Kolkata, India",
        travel_date_mode=TravelDateMode.FLEXIBLE,
        trip_duration_days=7,
        number_of_adults=2,
        budget_amount=Decimal(200000),
        budget_currency="INR",
        budget_type=BudgetType.STRICT,
    )

    assert request.maximum_budget == Decimal(200000)


def test_travel_request_rejects_zero_adults():
    with pytest.raises(ValidationError):
        TravelRequest(
            destination="Japan",
            origin="Kolkata, India",
            travel_date_mode=TravelDateMode.FLEXIBLE,
            trip_duration_days=7,
            number_of_adults=0,
        )


def test_travel_request_rejects_zero_trip_duration():
    with pytest.raises(ValidationError):
        TravelRequest(
            destination="Japan",
            origin="Kolkata, India",
            travel_date_mode=TravelDateMode.FLEXIBLE,
            trip_duration_days=0,
            number_of_adults=2,
        )


def test_travel_request_rejects_fixed_dates_without_departure_date():
    with pytest.raises(ValidationError, match="Departure date is required"):
        TravelRequest(
            destination="Japan",
            origin="Kolkata, India",
            travel_date_mode=TravelDateMode.FIXED,
            trip_duration_days=7,
            number_of_adults=2,
            return_date=date(2027, 4, 17),
        )


def test_travel_request_rejects_fixed_dates_without_return_date():
    with pytest.raises(ValidationError, match="Return date is required"):
        TravelRequest(
            destination="Japan",
            origin="Kolkata, India",
            travel_date_mode=TravelDateMode.FIXED,
            trip_duration_days=7,
            number_of_adults=2,
            departure_date=date(2027, 4, 10),
        )


def test_travel_request_rejects_return_date_before_departure():
    with pytest.raises(
        ValidationError,
        match="Return date must be later than departure date",
    ):
        TravelRequest(
            destination="Japan",
            origin="Kolkata, India",
            travel_date_mode=TravelDateMode.FIXED,
            trip_duration_days=7,
            number_of_adults=2,
            departure_date=date(2027, 4, 17),
            return_date=date(2027, 4, 10),
        )


def test_travel_request_rejects_mismatched_trip_duration():
    with pytest.raises(
        ValidationError,
        match="Trip duration must match the difference",
    ):
        TravelRequest(
            destination="Japan",
            origin="Kolkata, India",
            travel_date_mode=TravelDateMode.FIXED,
            trip_duration_days=5,
            number_of_adults=2,
            departure_date=date(2027, 4, 10),
            return_date=date(2027, 4, 17),
        )


def test_travel_request_rejects_invalid_currency():
    with pytest.raises(
        ValidationError,
        match="not a valid ISO 4217 currency code",
    ):
        TravelRequest(
            destination="Japan",
            origin="Kolkata, India",
            travel_date_mode=TravelDateMode.FLEXIBLE,
            trip_duration_days=7,
            number_of_adults=2,
            budget_amount=200000,
            budget_currency="XYZ",
            budget_type=BudgetType.STRICT,
        )


def test_travel_request_uses_mixed_transport_by_default():

    request = TravelRequest(
        destination="Japan",
        origin="Kolkata, India",
        travel_date_mode=TravelDateMode.FLEXIBLE,
        trip_duration_days=7,
        number_of_adults=2,
    )

    assert request.transport_preference == TransportPreference.MIXED


def test_travel_request_uses_destination_based_mode_by_default():

    request = TravelRequest(
        destination="Japan",
        origin="Kolkata, India",
        travel_date_mode=TravelDateMode.FLEXIBLE,
        trip_duration_days=7,
        number_of_adults=2,
    )

    assert request.trip_planning_mode == TripPlanningMode.DESTINATION_BASED


def test_travel_request_excludes_international_flights_by_default():
    request = TravelRequest(
        destination="Japan",
        origin="Kolkata, India",
        travel_date_mode=TravelDateMode.FLEXIBLE,
        trip_duration_days=7,
        number_of_adults=2,
    )

    assert request.include_international_flights is False


def test_travel_request_uses_empty_travel_interests_by_default():
    request = TravelRequest(
        destination="Japan",
        origin="Kolkata, India",
        travel_date_mode=TravelDateMode.FLEXIBLE,
        trip_duration_days=7,
        number_of_adults=2,
    )

    assert request.travel_interests == []


def test_travel_request_uses_empty_accessibility_requirements_by_default():
    request = TravelRequest(
        destination="Japan",
        origin="Kolkata, India",
        travel_date_mode=TravelDateMode.FLEXIBLE,
        trip_duration_days=7,
        number_of_adults=2,
    )

    assert request.accessibility_requirements == []


def test_travel_request_accepts_multiple_preferred_months():
    request = TravelRequest(
        destination="Japan",
        origin="Kolkata, India",
        travel_date_mode=TravelDateMode.FLEXIBLE,
        trip_duration_days=7,
        number_of_adults=2,
        preferred_travel_months=[3, 4, 10],
    )

    assert request.preferred_travel_months == [3, 4, 10]


def test_travel_request_rejects_invalid_preferred_month():
    with pytest.raises(ValidationError):
        TravelRequest(
            destination="Japan",
            origin="Kolkata, India",
            travel_date_mode=TravelDateMode.FLEXIBLE,
            trip_duration_days=7,
            number_of_adults=2,
            preferred_travel_months=[13],
        )


def test_travel_request_rejects_duplicate_preferred_months():
    with pytest.raises(
        ValidationError,
        match="Preferred travel months must not contain duplicates",
    ):
        TravelRequest(
            destination="Japan",
            origin="Kolkata, India",
            travel_date_mode=TravelDateMode.FLEXIBLE,
            trip_duration_days=7,
            number_of_adults=2,
            preferred_travel_months=[3, 4, 3],
        )


def test_travel_request_accepts_future_preferred_year():
    request = TravelRequest(
        destination="Japan",
        origin="Kolkata, India",
        travel_date_mode=TravelDateMode.FLEXIBLE,
        trip_duration_days=7,
        number_of_adults=2,
        preferred_travel_year=2027,
    )

    assert request.preferred_travel_year == 2027


def test_travel_request_rejects_past_preferred_year():
    with pytest.raises(
        ValidationError,
        match="Preferred travel year cannot be in the past",
    ):
        TravelRequest(
            destination="Japan",
            origin="Kolkata, India",
            travel_date_mode=TravelDateMode.FLEXIBLE,
            trip_duration_days=7,
            number_of_adults=2,
            preferred_travel_year=2025,
        )


def test_travel_request_accepts_valid_preferred_date_range():
    request = TravelRequest(
        destination="Japan",
        origin="Kolkata, India",
        travel_date_mode=TravelDateMode.FLEXIBLE,
        trip_duration_days=7,
        number_of_adults=2,
        preferred_travel_start_date=date(2027, 4, 10),
        preferred_travel_end_date=date(2027, 4, 25),
    )

    assert request.preferred_travel_start_date == date(2027, 4, 10)
    assert request.preferred_travel_end_date == date(2027, 4, 25)


def test_travel_request_rejects_invalid_preferred_date_range():
    with pytest.raises(
        ValidationError,
        match="Preferred travel end date cannot be earlier",
    ):
        TravelRequest(
            destination="Japan",
            origin="Kolkata, India",
            travel_date_mode=TravelDateMode.FLEXIBLE,
            trip_duration_days=7,
            number_of_adults=2,
            preferred_travel_start_date=date(2027, 4, 25),
            preferred_travel_end_date=date(2027, 4, 10),
        )


def test_travel_request_rejects_preferred_start_date_year_mismatch():
    with pytest.raises(
        ValidationError,
        match="Preferred travel start date must match",
    ):
        TravelRequest(
            destination="Japan",
            origin="Kolkata, India",
            travel_date_mode=TravelDateMode.FLEXIBLE,
            trip_duration_days=7,
            number_of_adults=2,
            preferred_travel_year=2027,
            preferred_travel_start_date=date(2028, 4, 10),
        )


def test_travel_request_rejects_preferred_end_date_year_mismatch():
    with pytest.raises(
        ValidationError,
        match="Preferred travel end date must match",
    ):
        TravelRequest(
            destination="Japan",
            origin="Kolkata, India",
            travel_date_mode=TravelDateMode.FLEXIBLE,
            trip_duration_days=7,
            number_of_adults=2,
            preferred_travel_year=2027,
            preferred_travel_end_date=date(2028, 4, 25),
        )


def test_travel_request_rejects_departure_year_mismatch():
    with pytest.raises(
        ValidationError,
        match="Departure date must match the preferred travel year",
    ):
        TravelRequest(
            destination="Japan",
            origin="Kolkata, India",
            travel_date_mode=TravelDateMode.FIXED,
            trip_duration_days=7,
            number_of_adults=2,
            preferred_travel_year=2027,
            departure_date=date(2028, 4, 10),
            return_date=date(2028, 4, 17),
        )
