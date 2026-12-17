
import httpx
import os

API_BASE_URL = os.getenv(
    "VOYAGEAI_API_URL",
    "http://localhost:8000/api/v1",
)


def create_travel_request(payload: dict) -> dict:
    """Submit a new travel request to the VoyageAI API."""

    response = httpx.post(
        f"{API_BASE_URL}/travel-requests",
        json=payload,
        timeout=30.0,
    )

    response.raise_for_status()

    return response.json()


def get_travel_requests() -> list[dict]:
    """Retrieve all saved travel requests from the VoyageAI API."""

    response = httpx.get(
        f"{API_BASE_URL}/travel-requests",
        timeout=30.0,
    )

    response.raise_for_status()

    return response.json()


def start_workflow(
    request_id: int,
    flight_selection: dict | None = None,
) -> dict:
    """Start the AI travel planning workflow for a saved request."""

    request_kwargs = {
        "timeout": 300.0,
    }

    if flight_selection is not None:
        request_kwargs["json"] = flight_selection

    response = httpx.post(
        f"{API_BASE_URL}/travel-requests/{request_id}/workflows",
        **request_kwargs,
    )

    response.raise_for_status()

    return response.json()


def resume_workflow(
    request_id: int,
    execution_id: int,
    user_response: dict,
) -> dict:
    """Resume an interrupted travel planning workflow."""

    response = httpx.post(
        f"{API_BASE_URL}/travel-requests/{request_id}/workflows/{execution_id}/resume",
        json={"user_response": user_response},
        timeout=300.0,
    )

    response.raise_for_status()

    return response.json()


def get_workflow_result(
    request_id: int,
    execution_id: int,
) -> dict:
    """Retrieve the latest results of a travel planning workflow."""

    response = httpx.get(
        f"{API_BASE_URL}/travel-requests/{request_id}/workflows/{execution_id}/result",
        timeout=30.0,
    )

    response.raise_for_status()

    return response.json()

def get_workflow_executions(request_id: int) -> list[dict]:
    """Retrieve all workflow executions for a travel request."""
    response = httpx.get(
        f"{API_BASE_URL}/travel-requests/{request_id}/workflows",
        timeout=30.0,
    )
    response.raise_for_status()
    return response.json()

def search_outbound_flights(payload: dict) -> list[dict]:
    """Search available outbound flights."""

    response = httpx.post(
        f"{API_BASE_URL}/flights/outbound",
        json=payload,
        timeout=90.0,
    )

    response.raise_for_status()

    return response.json()["flights"]


def search_return_flights(
    payload: dict,
    departure_token: str,
) -> list[dict]:
    """Search return flights for a selected outbound option."""

    response = httpx.post(
        f"{API_BASE_URL}/flights/return",
        params={"departure_token": departure_token},
        json=payload,
        timeout=90.0,
    )

    response.raise_for_status()

    return response.json()["flights"]


def select_round_trip_flights(
    outbound_flight: dict,
    return_flight: dict,
) -> dict:
    """Submit selected outbound and return flights."""

    response = httpx.post(
        f"{API_BASE_URL}/flights/select",
        json={
            "outbound_flight": outbound_flight,
            "return_flight": return_flight,
        },
        timeout=30.0,
    )

    response.raise_for_status()

    return response.json()["selection"]