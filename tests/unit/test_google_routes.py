
from unittest.mock import MagicMock, patch

import pytest

from voyageai.integrations.google_maps.routes import compute_route


@patch("voyageai.integrations.google_maps.routes.get_settings")
@patch("voyageai.integrations.google_maps.routes.httpx.Client")
def test_compute_route_returns_structured_result(
    mock_client_class,
    mock_get_settings,
):
    """Verify that Google Routes results are normalized."""

    mock_get_settings.return_value.google_maps_api_key = "test-api-key"

    mock_response = MagicMock()
    mock_response.json.return_value = {
        "routes": [
            {
                "distanceMeters": 5000,
                "duration": "600s",
                "polyline": {
                    "encodedPolyline": "test_encoded_polyline"
                },
            }
        ]
    }

    mock_client = mock_client_class.return_value.__enter__.return_value
    mock_client.post.return_value = mock_response

    result = compute_route(
        origin_latitude=34.9676945,
        origin_longitude=135.7791876,
        destination_latitude=34.9946662,
        destination_longitude=135.784661,
        origin="Grossmünster",
        destination="Old Town",
        travel_mode="WALK",
    )

    mock_client.post.assert_called_once()
    mock_response.raise_for_status.assert_called_once()

    assert result["distance_meters"] == 5000
    assert result["distance_km"] == 5.0
    assert result["duration"] == "600s"
    assert result["duration_seconds"] == 600.0
    assert result["origin"] == "Grossmünster"
    assert result["destination"] == "Old Town"
    assert result["encoded_polyline"] == "test_encoded_polyline"
    assert result["travel_mode"] == "WALK"


@patch("voyageai.integrations.google_maps.routes.get_settings")
def test_compute_route_rejects_missing_api_key(mock_get_settings):
    """Verify that a missing API key is rejected."""

    mock_get_settings.return_value.google_maps_api_key = ""

    with pytest.raises(ValueError, match="GOOGLE_MAPS_API_KEY is missing"):
        compute_route(
            34.967, 135.779, 34.994, 135.784,
            origin="Origin",
            destination="Destination",
        )


@patch("voyageai.integrations.google_maps.routes.get_settings")
def test_compute_route_rejects_invalid_latitude(mock_get_settings):
    """Verify that invalid latitude is rejected."""

    mock_get_settings.return_value.google_maps_api_key = "test-api-key"

    with pytest.raises(ValueError, match="Latitude must be between"):
        compute_route(
            95, 135.779, 34.994, 135.784,
            origin="Origin",
            destination="Destination",
        )


@patch("voyageai.integrations.google_maps.routes.get_settings")
def test_compute_route_rejects_invalid_longitude(mock_get_settings):
    """Verify that invalid longitude is rejected."""

    mock_get_settings.return_value.google_maps_api_key = "test-api-key"

    with pytest.raises(ValueError, match="Longitude must be between"):
        compute_route(
            34.967, 190, 34.994, 135.784,
            origin="Origin",
            destination="Destination",
        )


@patch("voyageai.integrations.google_maps.routes.get_settings")
def test_compute_route_rejects_unsupported_travel_mode(mock_get_settings):
    """Verify that unsupported travel modes are rejected."""

    mock_get_settings.return_value.google_maps_api_key = "test-api-key"

    with pytest.raises(ValueError, match="Unsupported travel mode"):
        compute_route(
            34.967,
            135.779,
            34.994,
            135.784,
            origin="Origin",
            destination="Destination",
            travel_mode="FLY",
        )


@patch("voyageai.integrations.google_maps.routes.get_settings")
@patch("voyageai.integrations.google_maps.routes.httpx.Client")
def test_compute_route_returns_none_when_no_route_found(
    mock_client_class,
    mock_get_settings,
):
    """Verify that an empty routes response returns None."""

    mock_get_settings.return_value.google_maps_api_key = "test-api-key"

    mock_response = MagicMock()
    mock_response.json.return_value = {"routes": []}

    mock_client = mock_client_class.return_value.__enter__.return_value
    mock_client.post.return_value = mock_response

    result = compute_route(
                34.967, 135.779, 34.994, 135.784,
                origin="Origin",
                destination="Destination",
            )

    assert result is None
