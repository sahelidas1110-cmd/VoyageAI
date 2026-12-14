
import httpx

from voyageai.core.config import get_settings


PLACES_TEXT_SEARCH_URL = (
    "https://places.googleapis.com/v1/places:searchText"
)

PLACES_FIELD_MASK = ",".join(
    [
        "places.id",
        "places.displayName",
        "places.formattedAddress",
        "places.location",
        "places.types",
        "places.googleMapsUri",
    ]
)


def search_places(
    query: str,
    max_results: int = 10,
) -> list[dict]:
    """Search for places using Google Places API (New)."""

    settings = get_settings()

    if not settings.google_maps_api_key:
        raise ValueError(
            "GOOGLE_MAPS_API_KEY is missing. "
            "Please configure it in your .env file."
        )

    if not query.strip():
        raise ValueError("Search query cannot be empty.")

    if not 1 <= max_results <= 20:
        raise ValueError("max_results must be between 1 and 20.")

    headers = {
        "Content-Type": "application/json",
        "X-Goog-Api-Key": settings.google_maps_api_key,
        "X-Goog-FieldMask": PLACES_FIELD_MASK,
    }

    payload = {
        "textQuery": query,
        "pageSize": max_results,
    }

    with httpx.Client(timeout=15.0) as client:
        response = client.post(
            PLACES_TEXT_SEARCH_URL,
            headers=headers,
            json=payload,
        )

        response.raise_for_status()

    data = response.json()

    return [
        {
            "place_id": place.get("id"),
            "name": place.get("displayName", {}).get("text"),
            "address": place.get("formattedAddress"),
            "latitude": place.get("location", {}).get("latitude"),
            "longitude": place.get("location", {}).get("longitude"),
            "types": place.get("types", []),
            "google_maps_url": place.get("googleMapsUri"),
        }
        for place in data.get("places", [])
    ]
