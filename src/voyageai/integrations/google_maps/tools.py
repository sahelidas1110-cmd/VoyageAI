
from langchain_core.tools import tool

from voyageai.integrations.google_maps.places import search_places
from voyageai.integrations.google_maps.routes import compute_route


GOOGLE_MAPS_TRAVEL_MODE_MAPPING = {
    "TRAIN": "TRANSIT",
    "BUS": "TRANSIT",
    "PUBLIC_TRANSPORT": "TRANSIT",
    "WALKING": "WALK",
    "CYCLING": "BICYCLE",
    "CAR_RENTAL": "DRIVE",
    "PRIVATE_TRANSFER": "DRIVE",
    "TAXI": "DRIVE",
}


@tool
def search_attractions(
    query: str,
    max_results: int = 10,
) -> list[dict]:
    """Find real attractions and places matching a travel-related search query.

    Returns place names, addresses, coordinates, types,
    and Google Maps URLs.
    """
    return search_places(
        query=query,
        max_results=max_results,
    )


@tool
def calculate_travel_route(
    origin_latitude: float,
    origin_longitude: float,
    destination_latitude: float,
    destination_longitude: float,
    origin: str,
    destination: str,
    travel_mode: str = "WALK",
) -> dict:
    """Calculate travel distance and estimated duration between two places.

    Use coordinates returned by search_attractions.
    Supported travel modes are DRIVE, WALK, BICYCLE, and TRANSIT.
    Returns distance, duration, and encoded route geometry.
    """

    normalized_mode = travel_mode.strip().upper()

    route_travel_mode = GOOGLE_MAPS_TRAVEL_MODE_MAPPING.get(
        normalized_mode,
        normalized_mode,
    )

    result = compute_route(
        origin_latitude=origin_latitude,
        origin_longitude=origin_longitude,
        destination_latitude=destination_latitude,
        destination_longitude=destination_longitude,
        origin=origin,
        destination=destination,
        travel_mode=route_travel_mode,
    )

    if result is None:
        return {"route_found": False}

    return {
        "route_found": True,
        **result,
    }
