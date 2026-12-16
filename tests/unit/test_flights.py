
from decimal import Decimal

import pytest
from pydantic import ValidationError

from voyageai.schemas.flights import (
    AirportDetails,
    FlightSegment,
    Layover,
    FlightOption,
    RoundTripFlightSelection,
)
from voyageai.integrations.serpapi.flights import normalize_flight_option
from voyageai.integrations.serpapi.flights import build_round_trip_selection

@pytest.fixture
def flight_option():
    return FlightOption(
        segments=[
            FlightSegment(
                departure_airport=AirportDetails(
                    name="Kolkata Airport",
                    airport_code="CCU",
                    time="2027-01-20T12:40:00",
                ),
                arrival_airport=AirportDetails(
                    name="Dubai Airport",
                    airport_code="DXB",
                    time="2027-01-20T21:15:00",
                ),
                airline="IndiGo",
                flight_number="6E 1471",
                duration_minutes=270,
                travel_class="Economy",
            )
        ],
        layovers=[
            Layover(
                airport_name="Chennai Airport",
                airport_code="MAA",
                duration_minutes=195,
            )
        ],
        total_duration_minutes=605,
        total_price=Decimal("86214"),
        currency="INR",
    )


def test_valid_flight_option(flight_option):
    assert flight_option.currency == "INR"
    assert flight_option.total_price == Decimal("86214")
    assert len(flight_option.segments) == 1
    assert len(flight_option.layovers) == 1


def test_flight_option_rejects_zero_price(flight_option):
    data = flight_option.model_dump()
    data["total_price"] = Decimal("0")

    with pytest.raises(ValidationError):
        FlightOption(**data)


def test_flight_option_requires_at_least_one_segment(flight_option):
    data = flight_option.model_dump()
    data["segments"] = []

    with pytest.raises(ValidationError):
        FlightOption(**data)


def test_flight_option_rejects_invalid_currency(flight_option):
    data = flight_option.model_dump()
    data["currency"] = "IND"

    with pytest.raises(ValidationError):
        FlightOption(**data)


def test_valid_round_trip_selection(flight_option):
    selection = RoundTripFlightSelection(
        outbound_flight=flight_option,
        return_flight=flight_option,
        total_flight_cost=Decimal("172428"),
        currency="INR",
    )

    assert selection.total_flight_cost == Decimal("172428")
    assert selection.currency == "INR"


def test_round_trip_rejects_zero_total_cost(flight_option):
    with pytest.raises(ValidationError):
        RoundTripFlightSelection(
            outbound_flight=flight_option,
            return_flight=flight_option,
            total_flight_cost=Decimal("0"),
            currency="INR",
        )


def test_normalize_flight_option():
    """Convert a SerpApi flight response into a validated FlightOption."""

    raw_option = {
        "flights": [
            {
                "departure_airport": {
                    "name": "Netaji Subhash Chandra Bose International Airport",
                    "id": "CCU",
                    "time": "2027-01-20 12:40",
                },
                "arrival_airport": {
                    "name": "Dubai International Airport",
                    "id": "DXB",
                    "time": "2027-01-20 21:15",
                },
                "duration": 605,
                "airline": "IndiGo",
                "flight_number": "6E 833",
                "airplane": "Airbus A321neo",
                "travel_class": "Economy",
            }
        ],
        "layovers": [
            {
                "duration": 195,
                "name": "Chennai International Airport",
                "id": "MAA",
            }
        ],
        "total_duration": 605,
        "price": 93686,
    }

    result = normalize_flight_option(
        raw_option=raw_option,
        currency="INR",
    )

    assert result.total_price == Decimal("93686")
    assert result.currency == "INR"
    assert result.total_duration_minutes == 605
    assert len(result.segments) == 1
    assert result.segments[0].airline == "IndiGo"
    assert result.segments[0].departure_airport.airport_code == "CCU"
    assert result.segments[0].arrival_airport.airport_code == "DXB"
    assert len(result.layovers) == 1
    assert result.layovers[0].airport_code == "MAA"

def test_build_round_trip_selection_uses_return_fare(flight_option):
    """Use the return-search fare as the round-trip fare."""

    outbound = flight_option.model_copy(
        update={"total_price": Decimal("86214")}
    )
    returning = flight_option.model_copy(
        update={"total_price": Decimal("93686")}
    )

    result = build_round_trip_selection(outbound, returning)

    assert result.total_flight_cost == Decimal("93686")
    assert result.currency == "INR"
    assert result.outbound_flight.total_price == Decimal("86214")
    assert result.return_flight.total_price == Decimal("93686")


def test_build_round_trip_selection_rejects_different_currencies(
    flight_option,
):
    """Reject outbound and return flights with different currencies."""

    outbound = flight_option
    returning = flight_option.model_copy(
        update={"currency": "USD"}
    )

    with pytest.raises(ValueError, match="currencies must match"):
        build_round_trip_selection(outbound, returning)