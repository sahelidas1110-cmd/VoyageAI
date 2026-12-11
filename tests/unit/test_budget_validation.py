from decimal import Decimal

import pytest
from pydantic import ValidationError

from voyageai.schemas.travel import TravelRequest


def test_valid_decimal_budget():
    request = TravelRequest(
        total_budget=Decimal("150000.75"),
        currency="INR",
        trip_duration_days=7,
        number_of_adults=2,
    )

    assert request.total_budget == Decimal("150000.75")
    assert isinstance(request.total_budget, Decimal)


def test_zero_budget_is_rejected():
    with pytest.raises(ValidationError):
        TravelRequest(
            total_budget=Decimal("0"),
            trip_duration_days=7,
            number_of_adults=2,
        )


def test_negative_budget_is_rejected():
    with pytest.raises(ValidationError):
        TravelRequest(
            total_budget=Decimal("-5000"),
            trip_duration_days=7,
            number_of_adults=2,
        )


def test_budget_can_be_omitted():
    request = TravelRequest(
        trip_duration_days=7,
        number_of_adults=2,
    )

    assert request.total_budget is None


def test_decimal_budget_json_serialization():
    request = TravelRequest(
        total_budget=Decimal("150000.75"),
        currency="INR",
        trip_duration_days=7,
        number_of_adults=2,
    )

    json_output = request.model_dump_json()

    assert '"total_budget":"150000.75"' in json_output
