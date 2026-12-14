
from unittest.mock import MagicMock, patch

import pytest

from voyageai.integrations.google_maps.places import search_places


@patch("voyageai.integrations.google_maps.places.get_settings")
@patch("voyageai.integrations.google_maps.places.httpx.Client")
def test_search_places_returns_structured_results(
    mock_client_class,
    mock_get_settings,
):
    """Verify that Google Places results are correctly structured."""

    mock_get_settings.return_value.google_maps_api_key = "test-api-key"

    mock_response = MagicMock()
    mock_response.json.return_value = {
        "places": [
            {
                "id": "place_123",
                "displayName": {"text": "Kinkaku-ji"},
                "formattedAddress": "1 Kinkakujicho, Kyoto, Japan",
                "location": {
                    "latitude": 35.0394,
                    "longitude": 135.7292,
                },
                "types": ["tourist_attraction"],
                "googleMapsUri": "https://maps.google.com/example",
            }
        ]
    }

    mock_client = mock_client_class.return_value.__enter__.return_value
    mock_client.post.return_value = mock_response

    results = search_places("Temples in Kyoto")

    mock_client.post.assert_called_once()
    mock_response.raise_for_status.assert_called_once()

    assert len(results) == 1
    assert results[0]["name"] == "Kinkaku-ji"
    assert results[0]["place_id"] == "place_123"
    assert results[0]["latitude"] == 35.0394
    assert results[0]["longitude"] == 135.7292


@patch("voyageai.integrations.google_maps.places.get_settings")
def test_search_places_rejects_missing_api_key(mock_get_settings):
    """Verify that a missing Google Maps API key is rejected."""

    mock_get_settings.return_value.google_maps_api_key = ""

    with pytest.raises(ValueError, match="GOOGLE_MAPS_API_KEY is missing"):
        search_places("Temples in Kyoto")


def test_search_places_rejects_empty_query():
    """Verify that an empty search query is rejected."""

    with pytest.raises(ValueError, match="Search query cannot be empty"):
        search_places("   ")


def test_search_places_rejects_invalid_max_results():
    """Verify that invalid result limits are rejected."""

    with pytest.raises(ValueError, match="max_results must be between 1 and 20"):
        search_places("Temples in Kyoto", max_results=25)
