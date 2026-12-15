
from unittest.mock import patch

import pytest

from voyageai.integrations.google_maps.tools import (
    search_attractions,
    calculate_travel_route,
)


@patch("voyageai.integrations.google_maps.tools.search_places")
def test_search_attractions_invokes_places_provider(mock_search):
    """Verify that the attraction tool calls Google Places."""

    mock_search.return_value = [
        {
            "place_id": "place_123",
            "name": "Kinkaku-ji",
            "latitude": 35.03937,
            "longitude": 135.72924,
        }
    ]

    result = search_attractions.invoke(
        {"query": "Temples in Kyoto", "max_results": 5}
    )

    mock_search.assert_called_once_with(
        query="Temples in Kyoto",
        max_results=5,
    )

    assert result[0]["name"] == "Kinkaku-ji"


@patch("voyageai.integrations.google_maps.tools.compute_route")
def test_calculate_travel_route_returns_route(mock_compute):
    """Verify that the route tool returns structured route information."""

    mock_compute.return_value = {
        "distance_meters": 5000,
        "distance_km": 5.0,
        "duration": "600s",
        "duration_seconds": 600.0,
        "encoded_polyline": "test_polyline",
        "travel_mode": "WALK",
        "origin": "Grossmünster",
        "destination": "Old Town",
    }

    result = calculate_travel_route.invoke(
        {
            "origin_latitude": 34.967,
            "origin_longitude": 135.779,
            "destination_latitude": 34.994,
            "destination_longitude": 135.784,
            "travel_mode": "WALK",
            "origin": "Grossmünster",
            "destination": "Old Town",
        }
    )

    assert result["route_found"] is True
    assert result["distance_km"] == 5.0
    assert result["duration_seconds"] == 600.0
    assert result["origin"] == "Grossmünster"
    assert result["destination"] == "Old Town"


@patch("voyageai.integrations.google_maps.tools.compute_route")
def test_calculate_travel_route_handles_missing_route(mock_compute):
    """Verify that a missing route is handled correctly."""

    mock_compute.return_value = None

    result = calculate_travel_route.invoke(
        {
            "origin_latitude": 34.967,
            "origin_longitude": 135.779,
            "destination_latitude": 34.994,
            "destination_longitude": 135.784,
            "origin": "Grossmünster",
            "destination": "Old Town",
        }
    )

    assert result == {"route_found": False}

@pytest.mark.parametrize(
    ("input_mode", "expected_mode"),
    [
        ("TRAIN", "TRANSIT"),
        ("BUS", "TRANSIT"),
        ("PUBLIC_TRANSPORT", "TRANSIT"),
        ("WALKING", "WALK"),
        ("CYCLING", "BICYCLE"),
        ("CAR_RENTAL", "DRIVE"),
        ("PRIVATE_TRANSFER", "DRIVE"),
        ("TAXI", "DRIVE"),
    ],
)
@patch("voyageai.integrations.google_maps.tools.compute_route")
def test_calculate_travel_route_maps_transportation_modes(
    mock_compute,
    input_mode,
    expected_mode,
):
    """Verify transportation preferences map to Google Maps modes."""

    mock_compute.return_value = {
        "distance_km": 5.0,
        "duration": "600s",
        "travel_mode": expected_mode,
    }

    calculate_travel_route.invoke(
        {
            "origin_latitude": 34.967,
            "origin_longitude": 135.779,
            "destination_latitude": 34.994,
            "destination_longitude": 135.784,
            "origin": "Grossmünster",
            "destination": "Old Town",
            "travel_mode": input_mode,
        }
    )

    assert mock_compute.call_args.kwargs["travel_mode"] == expected_mode