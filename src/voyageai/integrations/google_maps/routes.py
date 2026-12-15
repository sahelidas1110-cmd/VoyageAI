
import httpx

from voyageai.core.config import get_settings


ROUTES_API_URL = (
    "https://routes.googleapis.com/directions/v2:computeRoutes"
)

ROUTES_FIELD_MASK = (
    "routes.duration,"
    "routes.distanceMeters,"
    "routes.polyline.encodedPolyline"
)

SUPPORTED_TRAVEL_MODES = {
    "DRIVE",
    "WALK",
    "BICYCLE",
    "TRANSIT",
}


def compute_route(
    origin_latitude: float,
    origin_longitude: float,
    destination_latitude: float,
    destination_longitude: float,
    origin: str,
    destination: str,
    travel_mode: str = "DRIVE",
) -> dict | None:
    """Calculate a route between two geographic coordinates."""

    settings = get_settings()

    if not settings.google_maps_api_key:
        raise ValueError(
            "GOOGLE_MAPS_API_KEY is missing. "
            "Please configure it in your .env file."
        )

    coordinates = [
        origin_latitude,
        origin_longitude,
        destination_latitude,
        destination_longitude,
    ]

    if not all(-90 <= value <= 90 for value in (
        origin_latitude,
        destination_latitude,
    )):
        raise ValueError("Latitude must be between -90 and 90.")

    if not all(-180 <= value <= 180 for value in (
        origin_longitude,
        destination_longitude,
    )):
        raise ValueError("Longitude must be between -180 and 180.")

    travel_mode = travel_mode.upper()

    if travel_mode not in SUPPORTED_TRAVEL_MODES:
        raise ValueError(
            f"Unsupported travel mode: {travel_mode}"
        )

    headers = {
        "Content-Type": "application/json",
        "X-Goog-Api-Key": settings.google_maps_api_key,
        "X-Goog-FieldMask": ROUTES_FIELD_MASK,
    }

    payload = {
        "origin": {
            "location": {
                "latLng": {
                    "latitude": origin_latitude,
                    "longitude": origin_longitude,
                }
            }
        },
        "destination": {
            "location": {
                "latLng": {
                    "latitude": destination_latitude,
                    "longitude": destination_longitude,
                }
            }
        },
        "travelMode": travel_mode,
        "languageCode": "en",
        "units": "METRIC",
    }

    with httpx.Client(timeout=15.0) as client:
        response = client.post(
            ROUTES_API_URL,
            headers=headers,
            json=payload,
        )
        response.raise_for_status()

    data = response.json()
    routes = data.get("routes", [])

    if not routes:
        return None

    route = routes[0]

    duration = route.get("duration", "0s")

    duration_seconds = float(duration.rstrip("s"))

    hours, remainder = divmod(int(duration_seconds), 3600)
    minutes = remainder // 60

    if hours and minutes:
        formatted_duration = f"{hours} hr {minutes} min"
    elif hours:
        formatted_duration = f"{hours} hr"
    else:
        formatted_duration = f"{minutes} min"
        
     

    distance_meters = route.get("distanceMeters", 0)

    return {
        "origin": origin,
        "destination": destination,
        "distance_meters": distance_meters,
        "distance_km": round(distance_meters / 1000, 2),
        "duration": duration,
        "duration_seconds": duration_seconds,
        "formatted_duration": formatted_duration,
        "encoded_polyline": route.get(
            "polyline", {}
        ).get("encodedPolyline"),
        "travel_mode": travel_mode,
    }
