
import re
import httpx
from datetime import date
from voyageai.core.config import get_settings
from decimal import Decimal

from voyageai.schemas.flights import (
    AirportDetails,
    FlightOption,
    FlightSegment,
    Layover,
)
from voyageai.schemas.flights import RoundTripFlightSelection

FLIGHTS_API_URL = "https://serpapi.com/search.json"

SUPPORTED_TRAVEL_CLASSES = {1, 2, 3, 4}


def normalize_flight_option(
    raw_option: dict,
    currency: str,
    departure_token: str | None = None,
) -> FlightOption:
    """Convert a raw SerpApi flight option into a FlightOption schema."""

    segments = []

    for flight in raw_option["flights"]:
        departure = flight["departure_airport"]
        arrival = flight["arrival_airport"]

        segment = FlightSegment(
            departure_airport=AirportDetails(
                name=departure["name"],
                airport_code=departure["id"],
                time=departure["time"],
            ),
            arrival_airport=AirportDetails(
                name=arrival["name"],
                airport_code=arrival["id"],
                time=arrival["time"],
            ),
            airline=flight["airline"],
            flight_number=flight["flight_number"],
            airplane=flight.get("airplane"),
            duration_minutes=flight["duration"],
            travel_class=flight.get("travel_class"),
        )

        segments.append(segment)

    layovers = [
        Layover(
            airport_name=layover["name"],
            airport_code=layover["id"],
            duration_minutes=layover["duration"],
        )
        for layover in raw_option.get("layovers", [])
    ]

    return FlightOption(
        segments=segments,
        layovers=layovers,
        total_duration_minutes=raw_option["total_duration"],
        total_price=Decimal(str(raw_option["price"])),
        currency=currency.upper(),
        departure_token=departure_token,
    )



def _validate_flight_search(
    origin: str,
    destination: str,
    outbound_date: str,
    return_date: str,
    adults: int,
    travel_class: int,
) -> None:
    """Validate flight search inputs."""

    if not re.fullmatch(r"[A-Z]{3}", origin.upper()):
        raise ValueError("Origin must be a valid 3-letter airport code.")

    if not re.fullmatch(r"[A-Z]{3}", destination.upper()):
        raise ValueError("Destination must be a valid 3-letter airport code.")

    if origin.upper() == destination.upper():
        raise ValueError("Origin and destination cannot be the same.")

    try:
        outbound = date.fromisoformat(outbound_date)
        returning = date.fromisoformat(return_date)
    except ValueError as exc:
        raise ValueError("Dates must use YYYY-MM-DD format.") from exc

    if returning <= outbound:
        raise ValueError("Return date must be after outbound date.")

    if adults < 1:
        raise ValueError("At least one adult is required.")

    if travel_class not in SUPPORTED_TRAVEL_CLASSES:
        raise ValueError("Unsupported travel class.")


def _search_flights(params: dict) -> dict:
    """Send a request to the SerpApi Google Flights endpoint."""

    settings = get_settings()

    if not settings.serpapi_api_key:
        raise ValueError(
            "SERPAPI_API_KEY is missing. "
            "Please configure it in your .env file."
        )

    request_params = {
        **params,
        "engine": "google_flights",
        "api_key": settings.serpapi_api_key,
        "hl": "en",
        "gl": "in",
        "deep_search": params.get("deep_search", "true"),
        "output": "json",
    }

    print("ACTUAL SERPAPI REQUEST PARAMETERS:")
    print({
        key: value
        for key, value in request_params.items()
        if key != "api_key" and key != "departure_token"
    })

    with httpx.Client(timeout=60.0) as client:
        response = client.get(
            FLIGHTS_API_URL,
            params=request_params,
        )
        response.raise_for_status()

    data = response.json()

    if "error" in data:
        raise RuntimeError(
            f"SerpApi error: {data}"
        )

    return data


def search_outbound_flights(
    origin: str,
    destination: str,
    outbound_date: str,
    return_date: str,
    currency: str = "INR",
    adults: int = 1,
    travel_class: int = 1,
) -> dict:
    """Search outbound flights for a round-trip journey."""

    origin = origin.upper()
    destination = destination.upper()

    _validate_flight_search(
        origin,
        destination,
        outbound_date,
        return_date,
        adults,
        travel_class,
    )

    params = {
        "departure_id": origin,
        "arrival_id": destination,
        "type": "1",
        "outbound_date": outbound_date,
        "return_date": return_date,
        "currency": currency.upper(),
        "adults": adults,
        "travel_class": travel_class,
    }

    response = _search_flights(params)

    options = [
        option
        for option in (
            response.get("best_flights", [])
            + response.get("other_flights", [])
        )
        if option.get("price") is not None
    ]

    return [
        normalize_flight_option(
            raw_option=option,
            currency=currency,
            departure_token=option.get("departure_token"),
        )
        for option in options
    ]


def search_return_flights(
    origin: str,
    destination: str,
    outbound_date: str,
    return_date: str,
    departure_token: str,
    currency: str = "INR",
    adults: int = 1,
    travel_class: int = 1,
) -> dict:
    """Search return flights for a selected outbound itinerary."""

    origin = origin.upper()
    destination = destination.upper()

    _validate_flight_search(
        origin,
        destination,
        outbound_date,
        return_date,
        adults,
        travel_class,
    )

    if not departure_token.strip():
        raise ValueError("Departure token is required.")

    params = {
        "departure_id": origin,
        "arrival_id": destination,
        "type": "1",
        "outbound_date": outbound_date,
        "return_date": return_date,
        "currency": currency.upper(),
        "adults": adults,
        "travel_class": travel_class,
        "departure_token": departure_token,
        "deep_search": "false",
    }

    print("RETURN SEARCH PARAMETERS:")
    print({
        key: value
        for key, value in params.items()
        if key != "departure_token"
    })
    print("DEPARTURE TOKEN PRESENT:", bool(departure_token))
    print("DEPARTURE TOKEN LENGTH:", len(departure_token))

    response = _search_flights(params)

    options = [
        option
        for option in (
            response.get("best_flights", [])
            + response.get("other_flights", [])
        )
        if option.get("price") is not None
    ]

    return [
        normalize_flight_option(
            raw_option=option,
            currency=currency,
        )
        for option in options
    ]

def build_round_trip_selection(
    outbound_flight: FlightOption,
    return_flight: FlightOption,
) -> RoundTripFlightSelection:
    """Combine selected outbound and return flights."""

    if outbound_flight.currency != return_flight.currency:
        raise ValueError("Outbound and return flight currencies must match.")

    return RoundTripFlightSelection(
        outbound_flight=outbound_flight,
        return_flight=return_flight,
        total_flight_cost=return_flight.total_price,
        currency=return_flight.currency,
    )