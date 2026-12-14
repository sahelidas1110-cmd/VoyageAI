
from langchain_core.tools import tool

from voyageai.integrations.google_maps.places import search_places
from voyageai.integrations.google_maps.routes import compute_route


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
    travel_mode: str = "WALK",
) -> dict:
    """Calculate travel distance and estimated duration between two places.

    Use coordinates returned by search_attractions.
    Supported travel modes are DRIVE, WALK, BICYCLE, and TRANSIT.
    Returns distance, duration, and encoded route geometry.
    """
    result = compute_route(
        origin_latitude=origin_latitude,
        origin_longitude=origin_longitude,
        destination_latitude=destination_latitude,
        destination_longitude=destination_longitude,
        travel_mode=travel_mode,
    )

    if result is None:
        return {"route_found": False}

    return {
        "route_found": True,
        **result,
    }
